<?php
/** Run only in the root of a disposable WordPress test install. Creates posts. */
if (PHP_SAPI !== "cli" || getenv("SA_DISPOSABLE_WP") !== "1") {
    exit(1);
}
$_SERVER["HTTP_HOST"] = "example.org";
$_SERVER["SERVER_PROTOCOL"] = "HTTP/1.1";
$_SERVER["REQUEST_URI"] = "/";
$_SERVER["SERVER_NAME"] = "example.org";
$_SERVER["SERVER_PORT"] = 80;
require getcwd() . "/wp-load.php";
require_once ABSPATH . "wp-admin/includes/admin.php";
if ("sa-gp-child" !== get_stylesheet() || "example.org" !== wp_parse_url(home_url(), PHP_URL_HOST)) {
    exit(1);
}
wp_set_current_user(1);
function expect_sa($bool, $label)
{
    if (!$bool) {
        throw new Exception($label);
    }
}
$stamp = uniqid("sa-");
foreach (sa_agent_post_types() as $type) {
    if (!post_type_exists($type)) {
        continue;
    }
    $id = wp_insert_post(
        [
            "post_type" => $type,
            "post_title" => "تست",
            "post_name" => $stamp,
            "post_excerpt" => "بماند",
            "post_status" => "publish",
            "post_content" => "<p>قدیم</p>",
            "post_date" => "2024-01-01 13:00:00",
        ],
        true,
    );
    expect_sa(is_int($id), $type);
    $old = get_post($id);
    $d = [
        "post_type" => $type,
        "slug" => $stamp,
        "title" => "تازه",
        "content_html" => "<p>جدید</p>",
        "seo" => ["title" => "تازه سئو", "description" => "توضیحات", "og_title" => "اشتراک"],
        "faq" => [["q" => "الف", "a" => "ب"]],
        "sources" => [["title" => "منبع", "url" => "https://example.org/page"]],
    ];
    $plan = sa_gp_plan($d);
    expect_sa(get_the_title($id) === "تست", "preview");
    $b = sa_gp_apply($plan);
    $new = get_post($id);
    expect_sa(
        $b &&
            $new->post_name === $stamp &&
            $new->post_excerpt === "بماند" &&
            $new->post_status === $old->post_status &&
            $new->post_date === $old->post_date &&
            $new->post_content === "<p>جدید</p>" &&
            get_post_meta($id, "sa_og_title", true) === "اشتراک" &&
            count(sa_get_faq($id)) === 1,
        "write",
    );
    expect_sa(0 === sa_gp_apply(sa_gp_plan($d)), "replay");
    global $wpdb;
    $wpdb->update(
        $wpdb->posts,
        ["post_modified" => "2024-01-01 13:00:00", "post_modified_gmt" => "2024-01-01 09:30:00"],
        ["ID" => $id],
    );
    clean_post_cache($id);
    $patch = ["post_type" => $type, "slug" => $stamp, "seo" => ["title" => ""], "faq" => []];
    sa_gp_apply(sa_gp_plan($patch));
    $new = get_post($id);
    expect_sa(
        abs(time() - strtotime($new->post_modified_gmt . " UTC")) < 6 &&
            $new->post_modified === get_date_from_gmt($new->post_modified_gmt) &&
            get_post_meta($id, "sa_seo_title", true) === "" &&
            $new->post_title === "تازه" &&
            get_post_meta($id, "sa_og_title", true) === "اشتراک" &&
            get_post_meta($id, "sa_faq", true) === "[]",
        "meta date",
    );
    echo "$type OK\n";
}
$r = sa_health_scan(true);
echo "health: " . $r["totals"]["posts"] . "\n";
function reject_case($callable)
{
    try {
        $callable();
    } catch (RuntimeException $e) {
        return;
    }
    throw new Exception("unexpected acceptance");
}
$slug = uniqid("sareject-");
$id = wp_insert_post([
    "post_type" => "attraction",
    "post_status" => "draft",
    "post_name" => $slug,
    "post_title" => "abc",
]);
$d = ["post_type" => "attraction", "slug" => $slug];
foreach (
    [
        ["slug" => "no-such-article"],
        ["post_type" => "revision"],
        ["meta" => ["_private" => "v"]],
        ["meta" => ["sa_city_id" => -8]],
        ["faq" => [["q" => "a"]]],
        ["terms" => ["wrong" => [4]]],
        ["filter" => ["passed" => false]],
        ["featured_media" => -1],
        ["status" => "publish"],
    ]
    as $bad
) {
    reject_case(fn() => sa_gp_plan($bad + $d));
}
wp_set_current_user(0);
reject_case(fn() => sa_gp_plan($d));
wp_set_current_user(1);
$fn = wp_tempnam("test.zip");
$zip = new ZipArchive();
$zip->open($fn, ZipArchive::CREATE | ZipArchive::OVERWRITE);
$zip->addFromString("../article.json", "{}");
$zip->close();
reject_case(function () use ($fn) {
    $b = 100;
    sa_gp_read_zip($fn, $b);
});
unlink($fn);
$fail = function ($check, $pid, $key) {
    return $key === "sa_og_title" ? false : $check;
};
add_filter("update_post_metadata", $fail, 10, 3);
reject_case(
    fn() => sa_gp_apply(
        sa_gp_plan($d + ["title" => "broken", "seo" => ["title" => "a", "og_title" => "b"]]),
    ),
);
remove_filter("update_post_metadata", $fail, 10);
if (get_post($id)->post_title !== "abc" || metadata_exists("post", $id, "sa_seo_title")) {
    throw new Exception("rollback failed");
}
sa_tgbot_register_settings();
$secret = sa_tgbot_secret();
update_option("sa_telegram_bot", ["secret" => str_repeat("z", 32)]);
if ($secret !== sa_tgbot_secret() || strlen($secret) !== 32) {
    throw new Exception("secret changed");
}
echo "reject, rollback, secret OK\n";
