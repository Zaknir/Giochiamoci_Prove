import unittest

from scripts.generate_news import MARKDOWN, article_html


class ArticleTitleTests(unittest.TestCase):
    def test_default_title_gets_site_name(self):
        metadata = {"titolo": "Notizie & eventi", "percorso": "articoli/2026/prova.html"}
        html = article_html(metadata, MARKDOWN.parse("Anteprima."))
        self.assertIn("<title>Notizie &amp; eventi | Giochiamoci!</title>", html)
        self.assertIn("<h2>Notizie &amp; eventi</h2>", html)

    def test_custom_page_title_gets_site_name(self):
        metadata = {
            "titolo": "Titolo della news",
            "titolo_pagina": "Titolo personalizzato",
            "percorso": "articoli/2026/prova.html",
        }
        html = article_html(metadata, MARKDOWN.parse("Anteprima."))
        self.assertIn("<title>Titolo personalizzato | Giochiamoci!</title>", html)
        self.assertIn("<h2>Titolo della news</h2>", html)


if __name__ == "__main__":
    unittest.main()
