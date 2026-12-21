# WP Persian Extractor REST API

Stage 5 exposes the existing extraction, analysis, and exporter services under
`wp-persian-extractor/v1`. It does not duplicate the extractors or exporters.

## Base URL and routes

Replace `https://example.com` with the WordPress site URL:

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/wp-json/wp-persian-extractor/v1/fields` | Complete field catalog for every registered data type |
| `POST` | `/wp-json/wp-persian-extractor/v1/analyze` | Extract the selected data and return `summary` and `meta` |
| `POST` | `/wp-json/wp-persian-extractor/v1/export` | Export selected data as `csv`, `json`, `xlsx`, or `pdf` |

Every route requires an authenticated user with `manage_options`. A logged-in
user without that capability receives **403**. An unauthenticated request
receives **401**.

## Authentication

### Application Passwords / Basic Auth (external clients)

Create an Application Password in **WordPress Admin → Users → Profile →
Application Passwords**. Use the generated password, not the account's normal
password. Application Passwords should only be used over HTTPS; a local
WordPress development environment may explicitly allow HTTP.

WordPress core verifies the Basic credentials before the plugin's
`permission_callback` runs. The plugin then independently checks
`current_user_can( 'manage_options' )`.

```bash
export WP_URL='https://example.com'
export WP_USER='admin'
export WP_APP_PASSWORD='xxxx xxxx xxxx xxxx xxxx xxxx'

# curl constructs the Authorization: Basic ... header from these values.
curl --user "$WP_USER:$WP_APP_PASSWORD" \
  "$WP_URL/wp-json/wp-persian-extractor/v1/fields"
```

The equivalent explicit header (shown to document the protocol; prefer
`curl --user` so the credential is not placed in a shell command string) is:

```bash
Authorization: Basic base64(username:application_password)
```

Do not put the Application Password in a URL, query string, log payload, or
source repository.

### Dashboard cookie + `X-WP-Nonce`

Dashboard JavaScript must send the WordPress REST nonce in the
`X-WP-Nonce` header. The nonce action is `wp_rest` (for example,
`wp_create_nonce( 'wp_rest' )` or the localized `wpApiSettings.nonce`).
Cookie authentication without a valid nonce is rejected.

```bash
# Disposable example: log in through the browser first, or use a test cookie jar.
curl -c /tmp/wp-pe-cookies.txt -b /tmp/wp-pe-cookies.txt \
  "$WP_URL/wp-admin/admin-ajax.php?action=rest-nonce"
# Use the returned nonce value:
NONCE='replace-with-the-returned-nonce'

curl -b /tmp/wp-pe-cookies.txt \
  -H "X-WP-Nonce: $NONCE" \
  "$WP_URL/wp-json/wp-persian-extractor/v1/fields"
```

## Selection and filter format

`selections` is a non-empty JSON list. Each item has an allowed `type` and an
optional `fields` list. An empty or omitted `fields` list means all fields for
that type. Each type may appear only once. `meta` is accepted as an alias for
`postmeta`.

```json
{
  "selections": [
    {
      "type": "posts",
      "fields": ["post_id", "title", "content", "categories"],
      "filters": {"status": "publish"}
    },
    {
      "type": "pages",
      "fields": ["page_id", "title"]
    }
  ],
  "filters": {
    "posts": {"status": "publish"}
  }
}
```

The top-level `filters` object is optional and defaults to `{}`. It can contain
type-keyed filters, as above. A selection-level `filters` object takes
precedence for that selection. Filter keys and scalar values are recursively
sanitized; nested arrays are limited in depth. Unknown types and fields are
rejected rather than silently intersected away.

The canonical types are `posts`, `pages`, `postmeta`, `users`, `comments`,
`links`, and `seo`. Use `GET /fields` for the complete, current catalog and its
labels instead of copying a hard-coded list into a client.

## `GET /fields`

Application Password example:

```bash
curl --fail-with-body --user "$WP_USER:$WP_APP_PASSWORD" \
  "$WP_URL/wp-json/wp-persian-extractor/v1/fields" \
  --output fields.json
python3 -m json.tool fields.json
```

Successful response shape:

```json
{
  "fields": {
    "posts": ["post_id", "title", "content"],
    "pages": ["page_id", "title", "content"]
  },
  "labels": {"posts": {"post_id": "Post ID"}},
  "types": {"posts": "Posts"}
}
```

The actual response contains every field for all seven types; the shortened
JSON above only illustrates the structure.

## `POST /analyze`

```bash
curl --fail-with-body --user "$WP_USER:$WP_APP_PASSWORD" \
  -H 'Content-Type: application/json' \
  --data-binary @- \
  "$WP_URL/wp-json/wp-persian-extractor/v1/analyze" \
  --output analysis.json <<'JSON'
{
  "selections": [
    {
      "type": "posts",
      "fields": ["post_id", "title", "content", "categories"]
    }
  ],
  "filters": {
    "posts": {"status": "publish"}
  }
}
JSON
python3 -m json.tool analysis.json
```

The success response is a `WP_REST_Response` containing:

```json
{
  "summary": {"total_posts": 1, "avg_content_length": 137},
  "meta": {"plugin": "WP Persian Extractor", "version": "1.0.0"}
}
```

`summary` contains the analyzer's numeric metrics and `meta` contains the same
generation, selection, field-label, locale, and exporter metadata used by the
existing export path. The example values are illustrative, not fixed results.

## `POST /export`

The request adds a strict, case-sensitive `format` enum: `csv`, `json`, `xlsx`,
or `pdf`.

```bash
curl --fail-with-body --user "$WP_USER:$WP_APP_PASSWORD" \
  -H 'Content-Type: application/json' \
  --data-binary @- \
  "$WP_URL/wp-json/wp-persian-extractor/v1/export" \
  --dump-header export-csv.headers \
  --output export.csv <<'JSON'
{
  "selections": [
    {"type": "posts", "fields": ["post_id", "title", "content"]}
  ],
  "filters": {"posts": {"status": "publish"}},
  "format": "csv"
}
JSON
```

Run the same request with `"format": "json"`, `"format": "xlsx"`, or
`"format": "pdf"` and change the output filename accordingly:

```bash
# XLSX example; the response is the original workbook bytes.
curl --fail-with-body --user "$WP_USER:$WP_APP_PASSWORD" \
  -H 'Content-Type: application/json' \
  --data-binary '{"selections":[{"type":"posts","fields":["post_id","title"]}],"filters":{},"format":"xlsx"}' \
  "$WP_URL/wp-json/wp-persian-extractor/v1/export" \
  --dump-header export-xlsx.headers --output export.xlsx

# PDF example; the response is the original PDF bytes.
curl --fail-with-body --user "$WP_USER:$WP_APP_PASSWORD" \
  -H 'Content-Type: application/json' \
  --data-binary '{"selections":[{"type":"posts","fields":["post_id","title"]}],"filters":{},"format":"pdf"}' \
  "$WP_URL/wp-json/wp-persian-extractor/v1/export" \
  --dump-header export-pdf.headers --output export.pdf
```

For `csv`, `xlsx`, and `pdf`, the response has `Content-Disposition:
attachment`, `Content-Type`, `Content-Length`, `X-Content-Type-Options:
nosniff`, and no HTML escaping is applied to the exporter's bytes. For `json`,
the response is the JSON document itself (`meta`, `summary`, `selections`, and
`data`) and deliberately has no attachment header.

## Errors and rate limiting

Errors are returned as WordPress `WP_Error` responses with an appropriate HTTP
status:

| Status | Meaning |
| --- | --- |
| `400` | Empty/invalid selections, unknown type or field, invalid filters, or invalid format |
| `401` | Missing or invalid authentication/Application Password |
| `403` | Authenticated user lacks `manage_options`, or dashboard nonce is invalid |
| `429` | More than 10 export requests by the same user in the current 60-second window |
| `500` | Exporter, storage, audit-log, or other server-side failure |

Export attempts use the transient `wp_pe_export_rate_{user_id}`. The eleventh
request in the window receives `429` and a `Retry-After` header. The window is
per user and per WordPress site; it is not a global IP allowlist.

Example invalid-format check (expected `400`):

```bash
curl --user "$WP_USER:$WP_APP_PASSWORD" \
  -H 'Content-Type: application/json' \
  --data-binary '{"selections":[{"type":"posts","fields":["post_id"]}],"filters":{},"format":"exe"}' \
  -w '\nHTTP %{http_code}\n' \
  "$WP_URL/wp-json/wp-persian-extractor/v1/export"
```

Example unauthenticated check (expected `401`):

```bash
curl -w '\nHTTP %{http_code}\n' \
  "$WP_URL/wp-json/wp-persian-extractor/v1/fields"
```

## Audit log

Every matched successful or failed call to these three routes is inserted into
`$wpdb->prefix . 'wp_pe_logs'` with `user_id`, `action`, `payload`, and
`created_at`. Actions are `rest_fields`, `rest_analyze`, and `rest_export`.
The payload is valid, shortened JSON of at most **1,000 characters** and
contains route, method, status, success flag, sanitized request parameters,
and error code/message when applicable. Authorization headers, nonces, raw
export rows, and binary export content are never written to this log.

For a default `wp_` prefix, a read-only inspection query is:

```sql
SELECT id, user_id, action, payload, created_at
FROM wp_wp_pe_logs
ORDER BY id DESC
LIMIT 20;
```

## Whole-plugin hardening and deployment notes

- Handwritten PHP files and the TCPDF font metadata have direct-access guards.
  Admin output is escaped; admin-post export/preview/analysis shares the
  `wp_pe_export` nonce and `manage_options` check. The settings form uses
  `settings_fields()` and the preview result has its own nonce.
- REST args use `validate_callback` and `sanitize_callback`; extraction still
  uses the existing manager, analyzer, and exporters. Binary output is emitted
  through `rest_pre_serve_request`, not passed through `wp_json_encode` or
  HTML escaping.
- `uninstall.php` deletes `wp_pe_settings` and drops `$wpdb->prefix .
  'wp_pe_logs'`. **Back up first and replace the plugin as an update; do not
  delete the old plugin first**, because uninstall can remove settings/logs.
- Repository policy forbids committing `.htaccess`, so no `.htaccess` file is
  included in this change. For Apache, the server administrator must add the
  following deployment-only rules (the first block belongs in the plugin root
  and the second in `vendor/`); they are documentation, not active repository
  configuration:

```apache
# Plugin root: deny direct PHP requests and every vendor asset.
<IfModule mod_authz_core.c>
    <FilesMatch "\.php$">
        Require all denied
    </FilesMatch>
</IfModule>
<IfModule !mod_authz_core.c>
    <FilesMatch "\.php$">
        Order allow,deny
        Deny from all
    </FilesMatch>
</IfModule>
<IfModule mod_rewrite.c>
    RewriteEngine On
    RewriteRule ^vendor(?:/|$) - [F,L]
</IfModule>

# vendor/: deny every direct request.
<IfModule mod_authz_core.c>
    Require all denied
</IfModule>
<IfModule !mod_authz_core.c>
    Order allow,deny
    Deny from all
</IfModule>
```

IIS rules are supplied in the plugin root and `vendor/web.config` files. Nginx
does not read these files, so the server administrator must add an equivalent
rule, for example:

```nginx
location ~* /wp-content/plugins/wp-persian-extractor/vendor/ {
    deny all;
}
location ~* /wp-content/plugins/wp-persian-extractor/.*\.php$ {
    deny all;
}
```

These server rules deny direct HTTP requests only; WordPress's internal PHP
includes continue to work. Apache, IIS, and Nginx behavior was not exercised by
the PHP-WASM/Playground tests; test the rules on a staging site after deployment.
