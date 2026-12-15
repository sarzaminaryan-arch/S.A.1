<?php
/**
 * فاز ۶ (2.47.6): برگه‌های مینیفای باید با منبع هم‌گام باشند — سرآیند «source-sha256» در
 * *.min.css برابر SHA-256 فایل منبع است؛ وگرنه functions.php به منبع برمی‌گردد و سود CWV می‌پرد.
 * اجرا: php tests/test-css-min.php  (به‌روزرسانی: python3 tools/dev/minify-css.py)
 */
$sa_root = dirname( __DIR__ ) . '/';
$failed  = false;
foreach ( array( 'assets/css/child.css', 'assets/css/m3.css' ) as $src ) {
	$min = substr( $src, 0, -4 ) . '.min.css';
	if ( ! file_exists( $sa_root . $min ) ) {
		echo "FAIL: missing {$min}\n";
		$failed = true;
		continue;
	}
	$head = (string) file_get_contents( $sa_root . $min, false, null, 0, 120 );
	if ( ! preg_match( '/source-sha256:([0-9a-f]{64})/', $head, $m ) || hash_file( 'sha256', $sa_root . $src ) !== $m[1] ) {
		echo "FAIL: {$min} is stale — run python3 tools/dev/minify-css.py\n";
		$failed = true;
		continue;
	}
	if ( filesize( $sa_root . $min ) >= filesize( $sa_root . $src ) ) {
		echo "FAIL: {$min} is not smaller than its source\n";
		$failed = true;
	}
}
$functions = file_get_contents( $sa_root . 'functions.php' );
if ( false === strpos( $functions, "sa_child_css_path( 'assets/css/child.css' )" ) || false === strpos( $functions, "sa_child_css_path( 'assets/css/m3.css' )" ) ) {
	echo "FAIL: functions.php does not route child.css/m3.css through sa_child_css_path()\n";
	$failed = true;
}
if ( $failed ) {
	exit( 1 );
}
echo "PASS css-min in sync\n";
