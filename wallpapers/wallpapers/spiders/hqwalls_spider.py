import scrapy, json
from urllib.parse import urljoin

class HQWallsSpider(scrapy.Spider):
    name = "hqw"
    start_urls = [
        "https://web.archive.org/web/20250831162309/https://hdqwalls.com/category/girls-wallpapers",
    ]
    download_links = []
    test_run = True
    test_page_limit = 3

    if test_run:
        print("TEST RUN>>>>>>>>>>>>>>>>")
    else:
        print("NOT A TEST RUN>>>>>>>>>>>>>>>>")

    def parse_single(self, response):
        current_page_no = response.meta['page_no']
        print(f"scraping page_no {current_page_no} intermediate url: {response.url}")
        link_intermediate = response.xpath("//a[contains(normalize-space(text()), 'Download Original')]/@href").get()
        print(f"page_no {current_page_no} link_intermediate: {download_link}")

        if link_intermediate:
            url_split_array = link_intermediate.split("://")
            download_link = f"https://{url_split_array[-1]}"
            print(f"page_no {current_page_no} download link: {download_link}")

            yield {
            "url": download_link
            }

        else:
            print(f"No intermediate page URL found for page_no {current_page_no} url: {response.url}")

    def parse(self, response):
        current_page_no = response.xpath("//ul[@class='pagination']/li[@class='active']/a/text()").get().strip()
        print(f"PROCESSING PAGE NO: {current_page_no}")

        # stop after testing a few pages, if it's a test run
        if self.test_run:
            if int(current_page_no) >= self.test_page_limit:
                print(f"limit reached for TEST RUN: {self.test_page_limit}")
                return

        all_img_urls_in_page = response.xpath("//div[contains(@class, 'wall-resp')]/a[1]/@href").getall()
        print(f"found {len(all_img_urls_in_page)} imgs in page no: {current_page_no}")

        if self.test_run:
            # all_img_urls_in_page = all_img_urls_in_page[:3]
            pass

        for img_url in all_img_urls_in_page:
            print(f'going to thumb url: {img_url}')
            yield response.follow(img_url, callback=self.parse_single, meta={'page_no': current_page_no}) 

        next_page_link = response.xpath("//ul[@class='pagination']//a[normalize-space(text())='Next »']/@href").get()

        if next_page_link:
            next_page_url = urljoin(response.url, next_page_link)
            yield response.follow(next_page_url, callback=self.parse)

    def closed(self, reason):
        with open("wpw_imgs.txt", "w") as f:
            f.write("\n".join(self.download_links))


