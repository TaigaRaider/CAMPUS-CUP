"""
Layout and navigation tests for the CAMPUS-CUP TUI.

Usage:
    cd "TUI implementations"
    python -m unittest test_layout
"""

import unittest

from textual.widgets import Button, Input

from app import CampusCupApp
from screens.league_detail import LeagueDetailScreen
from screens.match_detail import MatchDetailScreen
from screens.team_detail import TeamDetailScreen
from store import store

WIDTH, HEIGHT = 120, 40


async def sign_in(app, pilot, username, password):
    await pilot.pause()
    app.screen.query_one("#username", Input).value = username
    app.screen.query_one("#password", Input).value = password
    app.screen.query_one("#login-btn", Button).press()
    await pilot.pause()
    await pilot.pause()


class LayoutTests(unittest.IsolatedAsyncioTestCase):
    def assert_content_beside_sidebar(self, screen):
        name = type(screen).__name__
        sidebar = screen.query_one("#app-sidebar").region
        content = screen.query_one("#main-content").region
        self.assertEqual(content.y, 0, f"{name}: content starts below the sidebar")
        self.assertEqual(content.x, sidebar.right, f"{name}: content is not beside the sidebar")
        self.assertEqual(content.height, HEIGHT, f"{name}: content is not full height")
        self.assertGreater(content.width, WIDTH // 2, f"{name}: content is too narrow")

    async def test_content_is_beside_the_sidebar_on_every_screen(self):
        app = CampusCupApp()
        async with app.run_test(size=(WIDTH, HEIGHT)) as pilot:
            await sign_in(app, pilot, "Jay", "jay")
            self.assert_content_beside_sidebar(app.screen)

            for name in ("discover", "profile"):
                app.switch_screen(name)
                await pilot.pause()
                await pilot.pause()
                self.assert_content_beside_sidebar(app.screen)

            for screen in (
                TeamDetailScreen(store.teams[0]),
                LeagueDetailScreen(store.leagues[0]),
                MatchDetailScreen(store.get_all_matches()[0]),
            ):
                app.push_screen(screen)
                await pilot.pause()
                await pilot.pause()
                self.assert_content_beside_sidebar(app.screen)

    def assert_text_is_visible(self, screen):
        """Every label and value has room to draw and sits inside the content's width."""
        name = type(screen).__name__
        for selector in (
            ".sidebar-title", ".sidebar-user", ".sidebar-role",
            ".detail-label", ".detail-value", ".badge",
            ".profile-name", ".profile-id",
            ".profile-field-label", ".profile-field-value",
        ):
            for widget in screen.query(selector):
                text = str(widget.render())
                where = f"{name} {selector} {text!r}"
                self.assertGreaterEqual(widget.content_size.height, 1, where)
                self.assertGreaterEqual(widget.content_size.width, len(text.strip()), where)
                self.assertLessEqual(widget.region.right, WIDTH, where)
        for card in screen.query(".detail-card"):
            self.assertLessEqual(card.region.right, WIDTH, f"{name} card runs off the screen")
            self.assertEqual(card.max_scroll_y, 0, f"{name} card cuts off its rows")

    async def test_labels_and_values_are_visible(self):
        app = CampusCupApp()
        async with app.run_test(size=(WIDTH, HEIGHT)) as pilot:
            await sign_in(app, pilot, "Jay", "jay")
            self.assert_text_is_visible(app.screen)

            app.switch_screen("profile")
            await pilot.pause()
            await pilot.pause()
            self.assert_text_is_visible(app.screen)

            for screen in (
                TeamDetailScreen(store.teams[0]),
                LeagueDetailScreen(store.leagues[0]),
                MatchDetailScreen(store.get_all_matches()[0]),
            ):
                with self.subTest(screen=type(screen).__name__):
                    app.push_screen(screen)
                    await pilot.pause()
                    await pilot.pause()
                    self.assert_text_is_visible(app.screen)

    async def test_dashboard_stat_cards_fit_on_screen(self):
        app = CampusCupApp()
        async with app.run_test(size=(WIDTH, HEIGHT)) as pilot:
            await sign_in(app, pilot, "Admin", "admin")
            cards = app.screen.query("StatCard")
            self.assertEqual(len(cards), 7)
            for card in cards:
                self.assertLessEqual(card.region.right, WIDTH)
                self.assertLessEqual(card.region.bottom, HEIGHT)


class SidebarNavigationTests(unittest.IsolatedAsyncioTestCase):
    async def test_every_admin_nav_button_opens_a_screen(self):
        expected = {
            "#nav-dashboard": "DashboardScreen",
            "#nav-discover": "DiscoverScreen",
            "#nav-profile": "ProfileScreen",
            "#nav-teams": "DiscoverScreen",
            "#nav-leagues": "DiscoverScreen",
        }
        for button, screen in expected.items():
            with self.subTest(button=button):
                app = CampusCupApp()
                async with app.run_test(size=(WIDTH, HEIGHT)) as pilot:
                    await sign_in(app, pilot, "Admin", "admin")
                    app.screen.query_one(button, Button).press()
                    await pilot.pause()
                    await pilot.pause()
                    self.assertEqual(type(app.screen).__name__, screen)


if __name__ == "__main__":
    unittest.main()
