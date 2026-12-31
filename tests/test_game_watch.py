import unittest
from unittest.mock import patch

import game_watch as watch


class WatchTests(unittest.TestCase):
    def test_a_live_process_never_closes_even_without_a_window(self):
        game = watch.Watch()
        identity = (10, 4321, 1.5)
        self.assertFalse(game.closed(None))
        self.assertFalse(game.closed(identity))
        with patch.object(watch, 'alive', return_value=True):
            for _ in range(5):
                self.assertFalse(game.closed(None))
        self.assertEqual((game.identity, game.misses), (identity, 0))

    def test_close_after_the_grace_and_only_once(self):
        game = watch.Watch()
        game.closed((10, 4321, 1.5))
        with patch.object(watch, 'alive', return_value=False):
            self.assertFalse(game.closed(None))
            self.assertTrue(game.closed(None))
            self.assertFalse(game.closed(None))
        self.assertIsNone(game.identity)

    def test_a_returning_window_keeps_the_session(self):
        game = watch.Watch()
        game.closed((10, 4321, 1.5))
        with patch.object(watch, 'alive', side_effect=[False, True, False, False]):
            self.assertFalse(game.closed(None))
            self.assertFalse(game.closed(None))
            self.assertFalse(game.closed(None))
            self.assertTrue(game.closed(None))

    def test_a_newer_window_replaces_the_remembered_session(self):
        game = watch.Watch()
        game.closed((10, 4321, 1.5))
        with patch.object(watch, 'alive', return_value=False):
            self.assertFalse(game.closed(None))
            self.assertFalse(game.closed((11, 9999, 2.5)))
            self.assertEqual(game.identity, (11, 9999, 2.5))
            self.assertFalse(game.closed(None))
            self.assertTrue(game.closed(None))

    def test_recycled_pid_is_not_the_same_game(self):
        with patch.object(watch.psutil, 'Process', side_effect=watch.psutil.Error('gone')):
            self.assertFalse(watch.alive((0, 4321, 1.0)))
        with patch.object(watch.psutil, 'Process') as process:
            process.return_value.is_running.return_value = True
            process.return_value.create_time.return_value = 2.0
            self.assertFalse(watch.alive((0, 4321, 1.0)))
            process.return_value.create_time.return_value = 1.0
            self.assertTrue(watch.alive((0, 4321, 1.0)))


if __name__ == '__main__':
    unittest.main()
