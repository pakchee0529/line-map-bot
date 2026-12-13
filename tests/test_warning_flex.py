import unittest

from line_flex_builder import build_flex_payload


def bubble(**card):
    return build_flex_payload({"cards": [card]})["contents"]


def annotations(result):
    body = result["body"]["contents"]
    separator = next(i for i, item in enumerate(body) if item["type"] == "separator")
    return body[separator + 1 :]


class WarningFlexTest(unittest.TestCase):
    def test_warning_stays_above_three_notes(self):
        result = bubble(
            status="partial",
            warnings=["終点は未特定です"],
            notes=["始点を表示中", "距離は概算です", "縮尺は自動です"],
        )
        items = annotations(result)
        self.assertEqual(
            [item["text"] for item in items],
            ["注意　終点は未特定です", "始点を表示中", "距離は概算です"],
        )
        self.assertNotEqual(items[0]["color"], items[1]["color"])
        self.assertTrue(all(item["wrap"] for item in items))

    def test_blanks_and_duplicates_do_not_use_slots(self):
        result = bubble(
            warnings=[None, "　", " 位置は概算です\n", "位置は概算です"],
            notes=["位置は概算です", "", " 北側 ", "北側", "南側"],
        )
        self.assertEqual(
            [item["text"] for item in annotations(result)],
            ["注意　位置は概算です", "北側", "南側"],
        )

    def test_blank_items_leave_no_separator(self):
        result = bubble(warnings=[" ", None], notes=["\n", "　"])
        types = [item["type"] for item in result["body"]["contents"]]
        self.assertNotIn("separator", types)

    def test_long_warning_is_one_wrapping_item_within_text_limit(self):
        warning = "位置を確認してください。" * 12
        item, = annotations(bubble(warnings=warning))
        self.assertTrue(item["wrap"])
        self.assertEqual(item["text"], ("注意　" + warning)[:119] + "…")

    def test_three_warnings_fill_all_slots_in_order(self):
        result = bubble(
            warnings=["始点を確認", "終点を確認", "経路を確認", "距離を確認"],
            notes=["補足"],
        )
        self.assertEqual(
            [item["text"] for item in annotations(result)],
            ["注意　始点を確認", "注意　終点を確認", "注意　経路を確認"],
        )

    def test_warning_does_not_change_status(self):
        for status, label in (
            ("partial", "一部未解決"),
            ("corrected", "補正あり"),
            ("unresolved", "候補確認"),
        ):
            with self.subTest(status=status):
                result = bubble(status=status, warnings=["位置を確認してください"])
                badge = result["body"]["contents"][0]["contents"][0]
                self.assertEqual(badge["text"], label)
                self.assertEqual(annotations(result)[0]["text"], "注意　位置を確認してください")

    def test_preview_opens_primary_map_and_secondary_link_keeps_priority(self):
        primary = "https://example.com/map/1"
        secondary = "https://example.com/map/2"
        result = bubble(
            status="partial",
            warnings=["終点は未特定です"],
            preview_url="https://example.com/preview.png",
            primary_url=primary,
            secondary_url=secondary,
            suggestion_text="試験柱2",
        )
        self.assertEqual(result["hero"]["action"], {"type": "uri", "uri": primary})
        actions = [button["action"] for button in result["footer"]["contents"]]
        self.assertEqual([action["uri"] for action in actions], [primary, secondary])

    def test_non_https_map_leaves_preview_inactive_and_candidate_available(self):
        result = bubble(
            status="unresolved",
            warnings=["位置は未特定です"],
            preview_url="https://example.com/preview.png",
            primary_url="http://example.com/map",
            suggestion_text="試験柱2",
        )
        self.assertNotIn("action", result["hero"])
        self.assertEqual(
            [button["action"] for button in result["footer"]["contents"]],
            [{"type": "message", "label": "候補を検索", "text": "試験柱2"}],
        )
