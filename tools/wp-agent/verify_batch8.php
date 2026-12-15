<?php
/** CLI: test actual B8–B11 packages with the theme's source policy and importer, no WP writes. */
if ( PHP_SAPI !== 'cli' ) {
    exit;
}
define( 'ABSPATH', __DIR__ . '/' );
function add_action() {}
function add_filter() {}
function sanitize_title( $s ) { return trim( strtolower( preg_replace( '/[^a-z0-9]+/', '-', $s ) ), '-' ); }
function wp_parse_url( $url, $component = -1 ) { return parse_url( $url, $component ); }
function wp_json_encode( $data, $flags = 0 ) { return json_encode( $data, $flags ); }

$root = dirname( __DIR__, 2 );
require_once $root . '/wp-content/themes/sarzaminaryan-child/inc/template-tags.php';
require_once $root . '/wp-content/themes/sarzaminaryan-child/inc/county-import.php';

$batch = $argv[1] ?? '8';
$counts = array( '8' => 11, '9' => 14, '10' => 9, '11' => 9 );
if ( ! isset( $counts[ $batch ] ) ) {
    throw new RuntimeException( 'Choose batch 8 to 11' );
}
$count = $counts[ $batch ];
$dir = $root . "/deliverables/county-import/batch{$batch}/";
$outer = new ZipArchive();
if ( true !== $outer->open( $dir . "batch{$batch}-counties.zip" ) || $count !== $outer->numFiles ) {
    throw new RuntimeException( "Expected $count nested county ZIPs" );
}
$seen = array();
$bad = 0;
for ( $i = 0; $i < $count; $i++ ) {
    $file = $outer->getNameIndex( $i );
    if ( ! preg_match( '/^[a-z-]+\.zip$/D', $file ) || isset( $seen[ $file ] ) ||
         file_get_contents( $dir . $file ) !== $outer->getFromIndex( $i ) ) {
        throw new RuntimeException( 'Missing, duplicate or mismatched file: ' . $file );
    }
    $seen[ $file ] = true;
    $zip = new ZipArchive();
    if ( true !== $zip->open( $dir . $file ) || 3 !== $zip->numFiles ) {
        throw new RuntimeException( $file );
    }
    $d = json_decode( $zip->getFromName( 'article.json' ), true, 512, JSON_THROW_ON_ERROR );
    if ( $d['slug'] . '.zip' !== $file || $d['registry_slug'] !== $d['slug'] || 28 !== count( $d['meta'] ) ||
         false === strpos( $zip->getFromName( 'filter-report.md' ), 'PASS' ) ) {
        throw new RuntimeException( 'Invalid package: ' . $file );
    }
    $d['content_html'] = $zip->getFromName( 'content.html' );
    $errors = sa_county_zip_validate( sa_county_zip_normalize( $d ) );
    $bad += (int) (bool) $errors;
    echo $file, ': ', $errors ? implode( '; ', $errors ) : 'PASS', PHP_EOL;
    $zip->close();
}
exit( $bad );
