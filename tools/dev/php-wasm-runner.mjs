#!/usr/bin/env node
/**
 * Run a child-theme PHP test file without a PHP binary, using PHP compiled to WebAssembly.
 *
 * Why: the sandbox has no PHP; CI is the only other place the theme's standalone tests run, and
 * its raw logs are often unreachable. This runs the same files locally in seconds.
 *
 * One-time setup (outside the repo, ~460 MB):
 *   mkdir -p /tmp/phpwasm && npm install --prefix /tmp/phpwasm --no-audit --no-fund @php-wasm/node
 * Usage (from the repo root):
 *   node tools/dev/php-wasm-runner.mjs tests/test-county-import.php [args...]
 *   node tools/dev/php-wasm-runner.mjs inc/county-import.php          # any theme file
 * Env: PHPWASM_NODE_MODULES (default /tmp/phpwasm/node_modules), PHPWASM_VERSION (default 8.3).
 *
 * Limits: request-style SAPI — no STDERR/STDOUT constants (tests may define them), no popen/proc_open,
 * no pdo_sqlite; anything needing a real WordPress install still belongs to CI.
 */
import { pathToFileURL } from 'node:url';
import { join } from 'node:path';

const nm = process.env.PHPWASM_NODE_MODULES || '/tmp/phpwasm/node_modules';
const { PHP } = await import(pathToFileURL(join(nm, '@php-wasm/universal/index.js')).href);
const { loadNodeRuntime, createNodeFsMountHandler } = await import(pathToFileURL(join(nm, '@php-wasm/node/index.js')).href);

const theme = new URL('../../wp-content/themes/sarzaminaryan-child/', import.meta.url).pathname.replace(/\/$/, '');
const [file, ...rest] = process.argv.slice(2);
if (!file) {
	console.error('usage: php-wasm-runner.mjs <theme-relative php file> [args...]');
	process.exit(2);
}

const php = new PHP(await loadNodeRuntime(process.env.PHPWASM_VERSION || '8.3', { emscriptenOptions: { processId: 1 } }));
await php.mount('/t', createNodeFsMountHandler(theme));
php.chdir('/t/tests');
const rel = file.replace(/^\/+/, '');
try {
	const res = await php.run({ code: `<?php $argv = ${JSON.stringify([rel, ...rest])}; require ${JSON.stringify('/t/' + rel)};` });
	if (res.errors) process.stderr.write(res.errors);
	process.stdout.write(res.text);
	process.exit(res.exitCode || 0);
} catch (err) {
	// A script that ends in `exit(1)` (a failing guard) is thrown as an error whose `response`
	// holds everything the script printed. Without this the report is lost in a stack dump.
	const res = err && err.response;
	if (!res) {
		throw err;
	}
	if (res.errors) process.stderr.write(res.errors);
	process.stdout.write(res.text);
	process.exit(res.exitCode || 1);
}
