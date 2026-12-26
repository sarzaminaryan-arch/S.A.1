#!/usr/bin/env python3
"""Build a JVM harness around the unchanged Android parser, validator and scanner."""

import argparse
import base64
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fetch_sources import github

HERE = Path(__file__).resolve().parent
APP = HERE.parents[1] / "app/src/main/java/com/pamisvpn/app"
KOTLIN_URL = "https://registry.npmjs.org/kotlin-compiler/-/kotlin-compiler-2.0.21.tgz"
KOTLIN_SHA512 = "au8JarUZNNrnY0QqXP62hyvKrgutLuF2qVpT4BXqy9lzDGKrRIePzPQMPq9hHLvNXIEK461AUuxNOyYkzAEO7g=="
JSON_URL = "https://codeload.github.com/stleary/JSON-java/tar.gz/f9b5587c87aaf02e4a5ed1991d48d6c05993624a"
JSON_SHA256 = "328777ec3f400c6de7b9d3f6c0918731f85fac064012c275dd55558287fd4661"
AOSP_SHA256 = "2e114d78c7a51fd063a595e9ccb63c5643528ca6884b25cf130ba38f4666ac0e"
AOSP_BLOB = "1f2a5a7ca9601821daba51beac3e2c655925b985"


def download(url, target):
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers={"User-Agent": "PamisVPN-live-health"}), timeout=90) as response:
                target.write_bytes(response.read())
            return
        except (HTTPError, URLError, TimeoutError):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def checked(path, algorithm, expected):
    value = hashlib.new(algorithm, path.read_bytes()).digest()
    actual = base64.b64encode(value).decode() if algorithm == "sha512" else value.hex()
    if actual != expected:
        raise RuntimeError(f"checksum mismatch for {path.name}")


def extract(path, target):
    if target.exists():
        return
    target.mkdir(parents=True)
    with tarfile.open(path) as archive:
        for member in archive.getmembers():
            if not member.name.startswith(("package/", "JSON-java-")):
                continue
            member_path = Path(member.name)
            relative = Path(*member_path.parts[1:])
            if not relative.parts or ".." in relative.parts:
                continue
            if member.isfile():
                destination = target / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source:
                    destination.write_bytes(source.read())


def java_tools():
    java_home = os.environ.get("JAVA_HOME")
    java = Path(java_home) / "bin/java" if java_home else shutil.which("java")
    javac = Path(java_home) / "bin/javac" if java_home else shutil.which("javac")
    if not java or not Path(java).is_file():
        raise RuntimeError("Java 17 is required (set JAVA_HOME or install a JDK)")
    if javac and not Path(javac).is_file():
        javac = None
    ecj = os.environ.get("ECJ_JAR")
    if not javac and not ecj:
        raise RuntimeError("javac is required; for a JRE-only sandbox set ECJ_JAR")
    return str(java), str(javac) if javac else None, ecj


def build(work):
    work.mkdir(parents=True, exist_ok=True)
    kotlin_archive = work / "kotlin-compiler-2.0.21.tgz"
    if not kotlin_archive.exists():
        download(KOTLIN_URL, kotlin_archive)
    checked(kotlin_archive, "sha512", KOTLIN_SHA512)
    kotlin = work / "kotlin"
    extract(kotlin_archive, kotlin)

    json_archive = work / "json-java-commit.tar.gz"
    if not json_archive.exists():
        download(JSON_URL, json_archive)
    checked(json_archive, "sha256", JSON_SHA256)
    json_dir = work / "json"
    extract(json_archive, json_dir)

    android = work / "android"
    android.mkdir(exist_ok=True)
    base64_file = android / "Base64.java"
    if not base64_file.exists():
        entry = github("repos/aosp-mirror/platform_frameworks_base/contents/core/java/android/util/Base64.java?ref=android-7.0.0_r1")
        if entry["sha"] != AOSP_BLOB:
            raise RuntimeError("unexpected Android Base64 source blob")
        base64_file.write_bytes(base64.b64decode(entry["content"]))
    checked(base64_file, "sha256", AOSP_SHA256)

    classes = work / "classes"
    if classes.exists():
        shutil.rmtree(classes)
    classes.mkdir()
    java, javac, ecj = java_tools()
    java_sources = sorted((json_dir / "src/main/java/org/json").glob("*.java")) + [base64_file]
    if not java_sources or len(java_sources) < 20:
        raise RuntimeError("JSON-java sources were not extracted")
    if javac:
        subprocess.run([javac, "-encoding", "UTF-8", "-d", str(classes), *map(str, java_sources)], check=True)
    else:
        subprocess.run([java, "-cp", ecj, "org.eclipse.jdt.internal.compiler.batch.Main", "-17", "-proc:none",
                        "-nowarn", "-d", str(classes), *map(str, java_sources)], check=True)

    app_sources = [APP / "model/Profile.kt", APP / "parser/LinkParser.kt", APP / "parser/Validator.kt",
                   APP / "core/XrayConfigBuilder.kt", APP / "health/HealthChecker.kt"]
    harness_sources = [HERE / "DiagnosticLog.kt", HERE / "CoreManager.kt", HERE / "LiveScan.kt"]
    classpath = os.pathsep.join([str(classes), str(kotlin / "lib/kotlin-stdlib.jar"),
                                 str(kotlin / "lib/kotlinx-coroutines-core-jvm.jar")])
    subprocess.run([java, "-Xmx1g", "-cp", str(kotlin / "lib/*"), "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler",
                    "-no-stdlib", "-no-reflect", "-jvm-target", "17", "-classpath", classpath,
                    "-d", str(classes), *map(str, app_sources + harness_sources)], check=True)
    print(f"harness compiled: {classes}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    args = parser.parse_args()
    build(args.work.resolve())


if __name__ == "__main__":
    main()
