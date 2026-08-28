import unittest

from app.collectors.free_web import parse_bing_results


class ParseBingResultsTests(unittest.TestCase):
    def test_parses_bing_result_titles_and_links(self) -> None:
        html = """
        <html><body>
            <ol>
                <li class="b_algo">
                    <h2><a href="https://example.com/coquette">Coquette outfit ideas</a></h2>
                </li>
                <li class="b_algo">
                    <h2><a href="https://example.com/old-money">Old money fashion trends</a></h2>
                </li>
            </ol>
        </body></html>
        """

        results = parse_bing_results(html)

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["title"], "Coquette outfit ideas")
        self.assertEqual(results[0]["url"], "https://example.com/coquette")


if __name__ == "__main__":
    unittest.main()
