import scrapy, json

class WPSpider(scrapy.Spider):
    name = "wp"
    start_urls = [
        "https://nevseoboi.com.ua/en/sexy-girls/",
    ]

    def parse_single(self, response):
        links = *response.css("div.shortikus a::attr(href)").getall(),
        unique_links = list(dict.fromkeys(links))

        with open("wp.txt", "a") as f:
            f.write("\n".join(unique_links))

    def parse(self, response):
        links = *response.css("div.shortikus a::attr(href)").getall(),
        unique_links = list(dict.fromkeys(links))

        with open("wp.txt", "a") as f:
            f.write("\n".join(unique_links))

        all_pages = response.css(".navigation a::attr(href)").getall()
        for page in all_pages:
            yield response.follow(page, callback=self.parse_single)



        # next_page = response.css(".navigation a::attr(href)").get()
        # if next_page is not None:
        #     yield response.follow(next_page, callback=self.parse)