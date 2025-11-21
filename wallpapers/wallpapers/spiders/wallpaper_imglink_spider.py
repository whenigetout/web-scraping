import scrapy

class WPSpider(scrapy.Spider):
    name = "wp_img_links"

    links = []
    with open("wp.txt", "r") as f:
        links = [line.strip() for line in f.readlines()]
    start_urls = links

    def parse(self, response):
        img_links = *response.css(".full-text a::attr(href)").getall(),
        unique_links = list(dict.fromkeys(img_links))

        with open("wp_imgs.txt", "a") as f:
            f.write("\n".join(unique_links))
            f.write("\n")
