"""Canonical Iran geographic registry and exact-match alias resolver."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..normalize import canonical_slug, normalize_code, normalize_slug, normalize_text

REGISTRY_DIR = Path(__file__).resolve().parent
DEFAULT_MASTERS_PATH = REGISTRY_DIR / "masters.json"
DEFAULT_ALIASES_PATH = REGISTRY_DIR / "aliases.json"

VALID_LEVELS = frozenset({"province", "county"})
PROVINCE_COUNT = 31
COUNTY_COUNT = 483
CENSUS_1395_COUNTY_COUNT = 429
NATIONAL_POPULATION_1395 = 79_926_270
NATIONAL_AREA_KM2_1395 = 1_628_771
NATIONAL_HOUSEHOLDS_1395 = 24_196_035


class GeoLookupError(KeyError):
    """Base error for strict geographic resolution failures."""


class UnknownGeoError(GeoLookupError):
    """Raised when a query has no exact match in masters or aliases."""


class AmbiguousGeoError(GeoLookupError):
    """Raised when a query matches multiple entities without disambiguation."""


@dataclass(frozen=True, slots=True)
class GeoEntity:
    """A single canonical province or county in Iran."""

    geo_id: str
    level: str
    official_code: str | None
    province_code: str
    province_geo_id: str | None
    province_slug: str
    slug: str
    canonical_slug: str
    name_fa: str
    name_en: str | None
    capital_fa: str | None
    in_census_1395: bool
    is_new: bool
    pending_page: bool
    status: str
    population_1395: int | None
    population_estimate: int | None
    area_km2: float | None
    lat: float | None
    lng: float | None
    divisions: dict[str, int] | None
    census_note: str | None
    covers_slugs: tuple[str, ...]

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> GeoEntity:
        return cls(
            geo_id=str(raw["geo_id"]),
            level=str(raw["level"]),
            official_code=None if raw.get("official_code") is None else str(raw["official_code"]),
            province_code=str(raw["province_code"]),
            province_geo_id=(
                None if raw.get("province_geo_id") is None else str(raw["province_geo_id"])
            ),
            province_slug=str(raw["province_slug"]),
            slug=str(raw["slug"]),
            canonical_slug=str(raw["canonical_slug"]),
            name_fa=str(raw["name_fa"]),
            name_en=None if raw.get("name_en") is None else str(raw["name_en"]),
            capital_fa=None if raw.get("capital_fa") is None else str(raw["capital_fa"]),
            in_census_1395=bool(raw["in_census_1395"]),
            is_new=bool(raw["is_new"]),
            pending_page=bool(raw["pending_page"]),
            status=str(raw["status"]),
            population_1395=raw.get("population_1395"),
            population_estimate=raw.get("population_estimate"),
            area_km2=raw.get("area_km2"),
            lat=raw.get("lat"),
            lng=raw.get("lng"),
            divisions=raw.get("divisions"),
            census_note=raw.get("census_note"),
            covers_slugs=tuple(raw.get("covers_slugs") or ()),
        )


@dataclass(frozen=True, slots=True)
class GeoAlias:
    """A single curated, exact-match alias entry pointing to one ``geo_id``."""

    alias: str
    geo_id: str
    level: str
    province_slug: str | None
    kind: str
    note: str | None = None

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> GeoAlias:
        return cls(
            alias=str(raw["alias"]),
            geo_id=str(raw["geo_id"]),
            level=str(raw["level"]),
            province_slug=(
                None if raw.get("province_slug") is None else str(raw["province_slug"])
            ),
            kind=str(raw["kind"]),
            note=None if raw.get("note") is None else str(raw["note"]),
        )


class GeoRegistry:
    """In-memory index over ``masters.json`` and ``aliases.json`` (exact match only)."""

    def __init__(
        self,
        entities: list[GeoEntity],
        aliases: list[GeoAlias],
        *,
        meta: dict[str, Any] | None = None,
    ) -> None:
        self.meta: dict[str, Any] = meta or {}
        self.entities: tuple[GeoEntity, ...] = tuple(entities)
        self.aliases: tuple[GeoAlias, ...] = tuple(aliases)

        self._by_id: dict[str, GeoEntity] = {}
        self._by_code: dict[str, GeoEntity] = {}
        self._by_level_slug: dict[tuple[str, str], GeoEntity] = {}
        self._by_level_canonical: dict[tuple[str, str], list[GeoEntity]] = {}
        self._by_name_key: dict[tuple[str, str | None, str], list[GeoEntity]] = {}
        self._by_alias_key: dict[tuple[str, str | None, str], str] = {}

        for entity in self.entities:
            if entity.geo_id in self._by_id:
                raise ValueError(f"Duplicate geo_id: {entity.geo_id}")
            self._by_id[entity.geo_id] = entity

            if entity.official_code is not None:
                code = normalize_code(entity.official_code)
                if code in self._by_code:
                    raise ValueError(f"Duplicate official_code: {code}")
                self._by_code[code] = entity

            ls_key = (entity.level, normalize_slug(entity.slug))
            if ls_key in self._by_level_slug:
                raise ValueError(f"Duplicate (level, slug): {ls_key}")
            self._by_level_slug[ls_key] = entity

            lc_key = (entity.level, normalize_slug(entity.canonical_slug))
            self._by_level_canonical.setdefault(lc_key, []).append(entity)

            for label in (entity.name_fa, entity.name_en):
                if not label:
                    continue
                norm = normalize_text(label)
                self._by_name_key.setdefault((entity.level, entity.province_slug, norm), []).append(
                    entity
                )
                self._by_name_key.setdefault((entity.level, None, norm), []).append(entity)

        for entry in self.aliases:
            if entry.geo_id not in self._by_id:
                raise ValueError(f"Alias {entry.alias!r} points to unknown geo_id {entry.geo_id}")
            norm_alias = normalize_text(entry.alias)
            key = (entry.level, entry.province_slug, norm_alias)
            existing = self._by_alias_key.get(key)
            if existing is not None and existing != entry.geo_id:
                raise ValueError(
                    f"Conflicting alias {key!r}: {existing} vs {entry.geo_id}"
                )
            self._by_alias_key[key] = entry.geo_id

    @classmethod
    def load(
        cls,
        masters_path: Path = DEFAULT_MASTERS_PATH,
        aliases_path: Path = DEFAULT_ALIASES_PATH,
    ) -> GeoRegistry:
        masters_doc = json.loads(masters_path.read_text(encoding="utf-8"))
        aliases_doc = json.loads(aliases_path.read_text(encoding="utf-8"))
        entities = [GeoEntity.from_dict(item) for item in masters_doc["entities"]]
        aliases = [GeoAlias.from_dict(item) for item in aliases_doc["aliases"]]
        return cls(entities, aliases, meta=masters_doc.get("meta", {}))

    @property
    def provinces(self) -> tuple[GeoEntity, ...]:
        return tuple(e for e in self.entities if e.level == "province")

    @property
    def counties(self) -> tuple[GeoEntity, ...]:
        return tuple(e for e in self.entities if e.level == "county")

    def by_geo_id(self, geo_id: str) -> GeoEntity | None:
        return self._by_id.get(geo_id.strip())

    def by_official_code(self, code: str | int) -> GeoEntity | None:
        return self._by_code.get(normalize_code(code))

    def by_slug(self, level: str, slug: str) -> GeoEntity | None:
        if level not in VALID_LEVELS:
            return None
        cleaned = normalize_slug(slug)
        exact = self._by_level_slug.get((level, cleaned))
        if exact is not None:
            return exact
        canon = self._by_level_canonical.get((level, canonical_slug(cleaned)), [])
        return canon[0] if len(canon) == 1 else None

    def resolve(
        self,
        query: str | int,
        *,
        level: str | None = None,
        province: str | None = None,
        strict: bool = True,
    ) -> GeoEntity | None:
        """Resolve a code, geo_id, slug, name, or curated alias by exact match.

        Order of deterministic checks:
        1. ``geo_id``
        2. Official SCI numeric code (2-digit province / 4-digit county)
        3. Exact ``(level, slug)`` and ``(level, canonical_slug)``
        4. Exact normalized ``name_fa`` / ``name_en`` (with and without explicit
           leading ``استان`` / ``شهرستان`` or trailing ``province``)
        5. Curated exact-match ``aliases.json`` (scoped to province first, then
           unscoped when unambiguous).

        When ``strict`` is True, raises ``UnknownGeoError`` or
        ``AmbiguousGeoError``. When False, returns ``None`` for unknown queries
        and still raises ``AmbiguousGeoError`` on ambiguity.
        """
        if level is not None and level not in VALID_LEVELS:
            raise ValueError(f"Invalid level {level!r}; expected one of {sorted(VALID_LEVELS)}")

        raw = str(query).strip()
        if not raw:
            if strict:
                raise UnknownGeoError("Empty geo query")
            return None

        prov_slug: str | None = None
        if province is not None:
            prov_entity = self.resolve(province, level="province", strict=strict)
            if prov_entity is None:
                return None
            prov_slug = prov_entity.slug

        # Infer level only when an explicit administrative qualifier is written.
        effective_level = level
        if effective_level is None:
            norm_hint = normalize_text(raw)
            if norm_hint.startswith("استان ") or norm_hint.endswith(" province"):
                effective_level = "province"
            elif norm_hint.startswith("شهرستان ") or norm_hint.endswith(" county"):
                effective_level = "county"

        # 1. Exact geo_id.
        hit = self._by_id.get(raw)
        if hit is not None and self._matches_scope(hit, effective_level, prov_slug):
            return hit

        # 2. Official numeric code.
        code = normalize_code(raw)
        if code.isdigit():
            hit = self._by_code.get(code)
            if hit is not None and self._matches_scope(hit, effective_level, prov_slug):
                return hit

        levels = (effective_level,) if effective_level is not None else ("province", "county")
        slug_q = normalize_slug(raw)
        canon_q = canonical_slug(slug_q)

        # 3. Exact slug, then canonical slug.
        slug_hits = [
            e
            for lv in levels
            if (e := self._by_level_slug.get((lv, slug_q))) is not None
            and self._matches_scope(e, effective_level, prov_slug)
        ]
        resolved = self._pick_unique(raw, slug_hits)
        if resolved is not None:
            return resolved

        canon_hits = [
            e
            for lv in levels
            for e in self._by_level_canonical.get((lv, canon_q), ())
            if self._matches_scope(e, effective_level, prov_slug)
        ]
        resolved = self._pick_unique(raw, canon_hits)
        if resolved is not None:
            return resolved

        # 4. Exact normalized name (raw normalized, then explicit prefix stripped).
        norm_raw = normalize_text(raw)
        norm_stripped = normalize_text(raw, strip_prefix=True)
        for norm in dict.fromkeys((norm_raw, norm_stripped)):
            if not norm:
                continue
            name_hits = self._lookup_names(norm, levels, prov_slug)
            resolved = self._pick_unique(raw, name_hits)
            if resolved is not None:
                return resolved

        # 5. Curated exact-match aliases (province-scoped first, then global).
        for norm in dict.fromkeys((norm_raw, norm_stripped)):
            if not norm:
                continue
            alias_hits = self._lookup_aliases(norm, levels, prov_slug)
            resolved = self._pick_unique(raw, alias_hits)
            if resolved is not None:
                return resolved

        if strict:
            raise UnknownGeoError(
                f"Unknown geo entity: {query!r} (level={level}, province={province})"
            )
        return None

    def _lookup_names(
        self, norm: str, levels: tuple[str, ...], prov_slug: str | None
    ) -> list[GeoEntity]:
        found: list[GeoEntity] = []
        for lv in levels:
            if prov_slug is not None:
                found.extend(self._by_name_key.get((lv, prov_slug, norm), ()))
            else:
                found.extend(self._by_name_key.get((lv, None, norm), ()))
        return found

    def _lookup_aliases(
        self, norm: str, levels: tuple[str, ...], prov_slug: str | None
    ) -> list[GeoEntity]:
        ids: list[str] = []
        if prov_slug is not None:
            for lv in levels:
                gid = self._by_alias_key.get((lv, prov_slug, norm))
                if gid is not None:
                    ids.append(gid)
            if ids:
                return [self._by_id[gid] for gid in dict.fromkeys(ids)]

        for lv in levels:
            gid = self._by_alias_key.get((lv, None, norm))
            if gid is not None:
                entity = self._by_id[gid]
                if self._matches_scope(entity, lv, prov_slug):
                    ids.append(gid)
        if ids:
            return [self._by_id[gid] for gid in dict.fromkeys(ids)]

        # Also check province-scoped aliases when no province was supplied,
        # returning all distinct targets so ambiguity raises AmbiguousGeoError.
        if prov_slug is None:
            for (lv, pslug, key_norm), gid in self._by_alias_key.items():
                if pslug is not None and lv in levels and key_norm == norm:
                    ids.append(gid)
        return [self._by_id[gid] for gid in dict.fromkeys(ids)]

    @staticmethod
    def _matches_scope(entity: GeoEntity, level: str | None, prov_slug: str | None) -> bool:
        if level is not None and entity.level != level:
            return False
        return not (prov_slug is not None and entity.province_slug != prov_slug)

    @staticmethod
    def _pick_unique(query: str, matches: list[GeoEntity]) -> GeoEntity | None:
        unique = list({e.geo_id: e for e in matches}.values())
        if not unique:
            return None
        if len(unique) == 1:
            return unique[0]
        ids = ", ".join(sorted(e.geo_id for e in unique))
        raise AmbiguousGeoError(f"Ambiguous geo query {query!r}: matches [{ids}]")
