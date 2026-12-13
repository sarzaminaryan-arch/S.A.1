<?php
/** Manual, administrator-only updates to the active GeneratePress child. */
defined( 'ABSPATH' ) || exit;

final class SA_GP_Delta {
	const BACKUP = 'sa_gp_last_delta_v1';
	const LOCK   = 'sa_gp_delta_write';
	const MIB    = 1048576;

	private static function check( $ok, $message = 'ساختار اصلاحیه معتبر نیست.' ) {
		if ( ! $ok ) { throw new RuntimeException( $message ); }
	}

	public static function allowed() {
		return current_user_can( 'manage_options' ) && current_user_can( 'install_themes' )
			&& current_user_can( 'update_themes' ) && wp_is_file_mod_allowed( 'sa_gp_delta' )
			&& ! is_multisite() && 'sa-gp-child' === get_stylesheet() && 'generatepress' === get_template();
	}

	private static function root() {
		self::check( self::allowed(), 'مجوز نصب پوسته یا دسترسی به پوستهٔ فعال وجود ندارد.' );
		$dir = untrailingslashit( get_stylesheet_directory() );
		self::check( ! is_link( $dir ) && 'sa-gp-child' === basename( $dir ) && realpath( $dir ) === realpath( SA_CHILD_DIR ) && is_dir( $dir ), 'مسیر پوسته معتبر نیست.' );
		return realpath( $dir );
	}

	private static function path( $root, $rel ) {
		self::check( is_string( $rel ) && strlen( $rel ) < 240 && preg_match( '~\A(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\.(?:php|css|js|json|svg|png|jpg|jpeg|webp|woff2?|ttf|md|txt)\z~D', $rel ), 'مسیر فایل مجاز نیست.' );
		foreach ( explode( '/', $rel ) as $part ) {
			$root .= '/' . $part;
			self::check( ! is_link( $root ), 'پیوند نمادین مجاز نیست.' );
		}
		self::check( ! file_exists( $root ) || ( is_file( $root ) && filesize( $root ) <= 2 * self::MIB ), 'نوع یا اندازهٔ فایل مقصد مجاز نیست.' );
		return $root;
	}

	private static function read( $path ) {
		if ( ! file_exists( $path ) ) { return null; }
		$data = @file_get_contents( $path );
		self::check( false !== $data, 'خواندن فایل ممکن نیست.' );
		return $data;
	}

	private static function digest( $data ) {
		return null === $data ? null : hash( 'sha256', $data );
	}

	private static function verify_version( $data, $version ) {
		self::check( is_string( $version ) && preg_match( '/^\d+\.\d+\.\d+$/D', $version ) &&
			isset( $data['functions.php'], $data['style.css'] ) &&
			false !== strpos( $data['functions.php'], "define( 'SA_CHILD_VERSION', '" . $version . "' );" ) &&
			preg_match( '/^Template: generatepress\r?$/m', $data['style.css'] ) &&
			preg_match( '/^Version: ' . preg_quote( $version, '/' ) . '\r?$/m', $data['style.css'] ), 'نسخه یا پوستهٔ والد هم‌خوان نیست.' );
	}

	private static function member( $zip, $name, $limit ) {
		$item = $zip->statName( $name );
		self::check( $item && $item['size'] <= $limit );
		$bytes = $zip->getFromName( $name, $limit + 1 );
		self::check( false !== $bytes && strlen( $bytes ) === $item['size'] );
		return $bytes;
	}

	/** Never extract a submitted path. Only numbered data members are accepted. */
	private static function plan( $file, $sha ) {
		$root = self::root();
		self::check( class_exists( 'ZipArchive' ) && function_exists( 'gzcompress' ) && function_exists( 'token_get_all' ), 'پشتیبانی ZIP، فشرده‌سازی و بررسی PHP لازم است.' );
		self::check( is_file( $file ) && filesize( $file ) <= 4 * self::MIB && preg_match( '/^[a-f0-9]{64}$/D', $sha ) && hash_equals( $sha, hash_file( 'sha256', $file ) ), 'کد کنترل با فایل برابر نیست یا فایل بیش از ۴ مگابایت است.' );
		$zip = new ZipArchive();
		self::check( true === $zip->open( $file, ZipArchive::CHECKCONS ), 'فایل فشرده قابل خواندن نیست.' );
		try {
			$m = json_decode( self::member( $zip, 'manifest.json', 65536 ), true, 6 );
			self::check( 'sa-gp-delta/1' === ( $m['format'] ?? '' ) && 'sa-gp-child' === ( $m['theme'] ?? '' ) && is_array( $m['files'] ?? null ) && count( $m['files'] ) <= 64 );
			self::check( SA_CHILD_VERSION === ( $m['base'] ?? null ) && is_string( $m['target'] ?? null ) && preg_match( '/^\d+\.\d+\.\d+$/D', $m['target'] ) && version_compare( $m['target'], SA_CHILD_VERSION, '>' ), 'این اصلاحیه برای نسخهٔ فعلی نیست.' );
			$old = $new = $seen = array();
			$members = 1;
			$a = $b = 0;
			foreach ( array_values( $m['files'] ) as $i => $row ) {
				self::check( is_array( $row ) && array_key_exists( 'old', $row ) && array_key_exists( 'new', $row ) && $row['old'] !== $row['new'] );
				$key = $row['path'] ?? '';
				$path = self::path( $root, $key );
				self::check( ! isset( $seen[ strtolower( $key ) ] ), 'مسیر تکراری است.' );
				$seen[ strtolower( $key ) ] = true;
				$old[ $key ] = self::read( $path );
				self::check( self::digest( $old[ $key ] ) === $row['old'], 'فایل محلی متفاوت است: ' . $key );
				$new[ $key ] = null;
				if ( null !== $row['new'] ) {
					++$members;
					$data = self::member( $zip, 'file-' . $i, 2 * self::MIB );
					self::check( self::digest( $data ) === $row['new'] );
					if ( '.php' === substr( $key, -4 ) ) {
						try { token_get_all( $data, TOKEN_PARSE ); } catch ( Throwable $e ) { throw new RuntimeException( 'خطای نگارش PHP در ' . $key ); }
					}
					$new[ $key ] = $data;
				}
				$a += strlen( (string) $old[ $key ] );
				$b += strlen( (string) $new[ $key ] );
				self::check( max( $a, $b ) <= 6 * self::MIB, 'حجم بازشده بیش از حد مجاز است.' );
			}
			self::check( $zip->numFiles === $members );
			self::verify_version( $old, SA_CHILD_VERSION );
			self::verify_version( $new, $m['target'] );
			return array( $m, $old, $new );
		} finally { $zip->close(); }
	}

	/** The backup is not a public archive. Authenticate it before any restore. */
	private static function save_backup( $m, $old ) {
		$payload = array();
		foreach ( $old as $key => $data ) {
			$payload[ $key ] = null === $data ? null : base64_encode( gzcompress( $data ) );
		}
		$text = wp_json_encode( array( $m, $payload ) );
		self::check( is_string( $text ) );
		$record = array( 'mac' => hash_hmac( 'sha256', $text, wp_salt( 'auth' ) ), 'data' => $text );
		update_option( self::BACKUP, $record, false );
		self::check( $record === get_option( self::BACKUP ), 'ذخیرهٔ پشتیبان ممکن نیست؛ نصب متوقف شد.' );
	}

	private static function backup() {
		$record = get_option( self::BACKUP );
		self::check( isset( $record['mac'], $record['data'] ) && hash_equals( hash_hmac( 'sha256', $record['data'], wp_salt( 'auth' ) ), $record['mac'] ), 'پشتیبان معتبری پیدا نشد.' );
		return json_decode( $record['data'], true );
	}

	/** Stage all files before replacing any. Bootstrap and version marker go last. */
	private static function write( $from, $to, $recover = true ) {
		$root = self::root();
		$staged = $done = array();
		$keys = array_values( array_diff( array_keys( $to ), array( 'functions.php', 'style.css' ) ) );
		foreach ( array( 'functions.php', 'style.css' ) as $key ) {
			if ( array_key_exists( $key, $to ) ) { $keys[] = $key; }
		}
		try {
			foreach ( $keys as $key ) {
				$path = self::path( $root, $key );
				$dir = dirname( $path );
				self::check( ( is_dir( $dir ) || wp_mkdir_p( $dir ) ) && is_writable( $dir ), 'پوشه قابل نوشتن نیست: ' . $key );
				self::check( self::read( $path ) === $from[ $key ], 'فایل از زمان بررسی تغییر کرده: ' . $key );
				if ( null === $to[ $key ] ) { continue; }
				$tmp = $dir . '/.sa-' . bin2hex( random_bytes( 16 ) ) . '.' . pathinfo( $key, PATHINFO_EXTENSION );
				$fp = @fopen( $tmp, 'xb' );
				self::check( false !== $fp, 'ایجاد فایل موقت ممکن نیست.' );
				$staged[ $key ] = $tmp;
				try {
					self::check( fwrite( $fp, $to[ $key ] ) === strlen( $to[ $key ] ) && fflush( $fp ), 'خطای نوشتن فایل موقت.' );
				} finally { fclose( $fp ); }
				self::check( @chmod( $tmp, file_exists( $path ) ? fileperms( $path ) & 0777 : 0644 ) && self::read( $tmp ) === $to[ $key ], 'کنترل فایل موقت ناموفق بود.' );
			}
			foreach ( $keys as $key ) {
				$path = self::path( $root, $key );
				self::check( self::read( $path ) === $from[ $key ], 'تداخل در تغییر فایل‌ها.' );
				self::check( isset( $staged[ $key ] ) ? @rename( $staged[ $key ], $path ) : @unlink( $path ), 'تعویض فایل ممکن نیست: ' . $key );
				unset( $staged[ $key ] );
				$done[ $key ] = true;
				clearstatcache( true, $path );
				if ( function_exists( 'opcache_invalidate' ) && '.php' === substr( $key, -4 ) ) { @opcache_invalidate( $path, true ); }
				self::check( self::read( $path ) === $to[ $key ], 'خطا در کنترل نهایی.' );
			}
		} catch ( Throwable $err ) {
			if ( $recover && $done ) {
				try { self::write( array_intersect_key( $to, $done ), array_intersect_key( $from, $done ), false ); }
				catch ( Throwable $failed ) { throw new RuntimeException( 'بازگشت خودکار کامل نشد. از پشتیبان یا بستهٔ کامل سالم استفاده کنید.' ); }
			}
			throw $err;
		} finally {
			foreach ( $staged as $tmp ) { @unlink( $tmp ); }
		}
	}

	private static function restore() {
		$root = self::root();
		list( $m, $payload ) = self::backup();
		self::check( in_array( SA_CHILD_VERSION, array( $m['target'], $m['base'] ), true ), 'پشتیبان مربوط به نسخهٔ فعلی نیست.' );
		$from = $to = $original = array();
		foreach ( $m['files'] as $row ) {
			$key = $row['path'];
			$data = self::read( self::path( $root, $key ) );
			$original[ $key ] = null === $payload[ $key ] ? null : gzuncompress( base64_decode( $payload[ $key ], true ), 2 * self::MIB );
			self::check( self::digest( $original[ $key ] ) === $row['old'], 'پشتیبان ناقص است.' );
			if ( $data === $original[ $key ] ) { continue; }
			self::check( self::digest( $data ) === $row['new'], 'فایل بعد از نصب ویرایش شده است: ' . $key );
			$from[ $key ] = $data;
			$to[ $key ] = $original[ $key ];
		}
		self::verify_version( $original, $m['base'] );
		self::write( $from, $to );
		delete_option( self::BACKUP );
		return $m['base'];
	}

	private static function apply( $file, $sha, $restore = false ) {
		self::root();
		require_once ABSPATH . 'wp-admin/includes/class-wp-upgrader.php';
		self::check( WP_Upgrader::create_lock( self::LOCK, 600 ), 'نصب دیگری در حال اجراست؛ کمی بعد دوباره تلاش کنید.' );
		try {
			if ( $restore ) {
				$version = self::restore();
			} else {
				list( $m, $old, $new ) = self::plan( $file, $sha );
				self::save_backup( $m, $old );
				self::write( $old, $new );
				$version = $m['target'];
			}
			wp_clean_themes_cache();
			do_action( 'litespeed_purge_all' );
			return $version;
		} finally { WP_Upgrader::release_lock( self::LOCK ); }
	}

	public static function screen() {
		if ( ! self::allowed() ) { wp_die( 'دسترسی مجاز نیست.' ); }
		echo '<div class="wrap" dir="rtl"><h1>مرکز به‌روزرسانی پوسته</h1><p>پوستهٔ فرزند سرزمین آریان · نسخهٔ بارگذاری‌شده: <bdi>' . esc_html( SA_CHILD_VERSION ) . '</bdi></p>';
		try {
			if ( isset( $_POST['sa_step'] ) ) {
				$step = sanitize_key( wp_unslash( $_POST['sa_step'] ) );
				$sha = strtolower( trim( sanitize_text_field( wp_unslash( $_POST['sha'] ?? '' ) ) ) );
				if ( 'preview' === $step ) {
					check_admin_referer( 'sa_delta_preview' );
					$file = $_FILES['delta']['tmp_name'] ?? '';
					self::check( UPLOAD_ERR_OK === ( $_FILES['delta']['error'] ?? -1 ) && is_uploaded_file( $file ), 'بارگذاری انجام نشد.' );
					list( $m ) = self::plan( $file, $sha );
					$key = 'sa_preview_' . get_current_user_id() . '_' . $sha;
					self::check( set_transient( $key, base64_encode( self::read( $file ) ), 900 ) || get_transient( $key ), 'ذخیرهٔ پیش‌نمایش ممکن نیست.' );
					echo '<div class="card"><h2>پیش‌نمایش نسخهٔ ' . esc_html( $m['target'] ) . '</h2><p>هنوز چیزی نصب نشده. پشتیبان قبلی با پشتیبان این تغییرات جایگزین می‌شود.</p><ul style="overflow-wrap:anywhere">';
					foreach ( $m['files'] as $row ) {
						echo '<li>' . ( null === $row['new'] ? 'حذف' : ( null === $row['old'] ? 'افزودن' : 'تعویض' ) ) . ' · <bdi>' . esc_html( $row['path'] ) . '</bdi></li>';
					}
					echo '</ul><form method="post"><input type="hidden" name="sa_step" value="apply"><input type="hidden" name="sha" value="' . esc_attr( $sha ) . '">';
					wp_nonce_field( 'sa_delta_apply_' . $sha );
					submit_button( 'پشتیبان‌گیری و نصب اصلاحیه' );
					echo '</form></div></div>';
					return;
				}
				if ( 'apply' === $step ) {
					check_admin_referer( 'sa_delta_apply_' . $sha );
					$key = 'sa_preview_' . get_current_user_id() . '_' . $sha;
					$encoded = get_transient( $key );
					self::check( $encoded, 'مهلت ۱۵ دقیقه‌ای پایان یافت. دوباره فایل را بررسی کنید.' );
					$file = wp_tempnam( 'sa-update.zip' );
					self::check( $file, 'فضای موقت در دسترس نیست.' );
					try {
						self::check( false !== file_put_contents( $file, base64_decode( $encoded, true ) ) );
						$version = self::apply( $file, $sha );
					} finally { @unlink( $file ); delete_transient( $key ); }
				} else {
					self::check( 'restore' === $step );
					check_admin_referer( 'sa_delta_restore_' . ( get_option( self::BACKUP )['mac'] ?? '' ) );
					$version = self::apply( null, null, true );
				}
				echo '<div class="notice notice-success"><p>نسخهٔ ' . esc_html( $version ) . ' نصب شد. کش سایت را پاک کنید و <a href="' . esc_url( admin_url( 'admin.php?page=sa-gp-delta' ) ) . '">نسخه را دوباره بررسی کنید</a>.</p></div></div>';
				return;
			}
		} catch ( Throwable $err ) {
			echo '<div class="notice notice-error"><p>' . esc_html( $err instanceof RuntimeException ? $err->getMessage() : 'عملیات کامل نشد. وضعیت فایل‌ها و پشتیبان را بررسی کنید.' ) . '</p></div>';
		}
		?>
		<div class="card"><h2>اصلاحیهٔ کوچک</h2>
		<p>فقط فایل اصلاحیهٔ معتبرِ مخصوص همین نسخه را انتخاب کنید. فایل کامل پوسته و بستهٔ مقاله اینجا نصب نمی‌شوند. پیش از نصب از سایت پشتیبان بگیرید.</p>
		<form method="post" enctype="multipart/form-data">
			<?php wp_nonce_field( 'sa_delta_preview' ); ?>
			<input type="hidden" name="sa_step" value="preview">
			<p><label>اصلاحیهٔ ZIP (تا ۴ مگابایت)<br><input type="file" style="max-width:100%" name="delta" accept=".zip" required></label></p>
			<p><label>کد کنترل SHA-256<br><input class="large-text code" name="sha" dir="ltr" pattern="[A-Fa-f0-9]{64}" required autocomplete="off"></label></p>
			<p>کد را از پیام تحویل مورد اعتماد کپی کنید، نه از داخل ZIP. هرگز بستهٔ ناشناس نصب نکنید.</p>
			<?php submit_button( 'بررسی و نمایش تغییرات' ); ?>
		</form></div>
		<?php
		if ( get_option( self::BACKUP ) ) {
			try {
				list( $m ) = self::backup();
				echo '<div class="card"><h2>بازگشت از آخرین اصلاحیه</h2><p>فقط فایل‌های اصلاحیهٔ ' . esc_html( $m['target'] ) . ' به وضعیت نسخهٔ ' . esc_html( $m['base'] ) . ' برمی‌گردند. مقالات و رسانه‌ها تغییر نمی‌کنند.</p><form method="post"><input type="hidden" name="sa_step" value="restore">';
				wp_nonce_field( 'sa_delta_restore_' . get_option( self::BACKUP )['mac'] );
				echo '<label><input type="checkbox" required> بازگشت را تأیید می‌کنم.</label>';
				submit_button( 'بازگردانی فایل‌ها', 'secondary' );
				echo '</form></div>';
			} catch ( Throwable $err ) { echo '<p>پشتیبان قابل تأیید نیست.</p>'; }
		}
		echo '</div>';
	}
}
add_action( 'admin_menu', static function () {
	if ( SA_GP_Delta::allowed() ) {
		add_submenu_page( 'sarzaminaryan', 'به‌روزرسانی پوسته', 'به‌روزرسانی پوسته', 'update_themes', 'sa-gp-delta', array( 'SA_GP_Delta', 'screen' ), 1 );
	}
}, 110 );
