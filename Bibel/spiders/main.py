import re
import scrapy

class BibleLinksSpider(scrapy.Spider):
    name = "bible_links"
    start_urls = ["https://www.die-bibel.de/bibel/EUE/GEN.1"]

    seen = set()

    def parse(self, response):
        if response.url in self.seen:
            return
        self.seen.add(response.url)

        title = response.css('ibep-bible-chapter h1::text').get()
        title = title.strip() if title else ""

        book = None
        chapter = None
        m = re.match(r"^(.*\D)\s+(\d+)\s*$", title)
        if m:
            book = m.group(1).strip()
            chapter = m.group(2).strip()
        else:
            book = title.strip() or None

        parts = [t.strip() for t in response.css('span[id^="EUE."] ibep-verse-text-renderer span::text').getall() if t and t.strip()]
        # text = "\n".join(parts)  # oder " ".join(parts) für Fließtext
        text = " ".join(parts)
        yield {
            "url": response.url,
            "book": book,
            "chapter": chapter,
            "passage_titles": [t.strip() for t in response.css('ibep-bible-passage span.text-grayMedium::text').getall() if t and t.strip()],
            "text": text,
        }

        # nächster Link
        next_href = response.css(r'a.text-grayDark.hover\:text-primary.pr-2::attr(href)').get()
        if not next_href:
            return

        next_url = response.urljoin(next_href)
        if next_url in self.seen:
            return

        yield response.follow(next_url, callback=self.parse)