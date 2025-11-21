import scrapy, json
from urllib.parse import urljoin

class WallpaperswideSpider(scrapy.Spider):
    name = "wpw"
    start_urls = [
        "https://wallpaperswide.com/girls-desktop-wallpapers.html",
    ]
    download_links = []
    test_run = False
    test_page_limit = 2

    def parse_single(self, response):
        print(f"scraping url: {response.url}")
        link_4k = response.xpath("//a[text()='3840x2160']/@href").get()
        link_2k = response.xpath("//a[text()='2560x1440']/@href").get()

        download_link = link_4k if link_4k else link_2k
        if download_link:
            download_link = urljoin(response.url, download_link)
            print(f"FOUND DOWNLOAD URL: {download_link}")
 
            # yield as a Scrapy item
            yield {
                "url": download_link
            }
        else:
            print(f"No URL found for {response.url}")

        self.download_links.append(download_link)

    def parse(self, response):
        current_page_no = response.xpath("//span[@class='selected']/text()").get().strip()
        print(f"PROCESSING PAGE NO: {current_page_no}")

        # stop after testing a few pages, if it's a test run
        if self.test_run:
            if int(current_page_no) >= self.test_page_limit:
                return

        all_img_urls_in_page = response.xpath("//li[@class='wall']//div[@class='mini-hud']/a/@href").getall()
        all_img_urls_in_page = [urljoin(response.url, item) for item in all_img_urls_in_page]
        print(f"found {len(all_img_urls_in_page)} imgs in page no: {current_page_no}")

        if self.test_run:
            all_img_urls_in_page = all_img_urls_in_page[:3]

        for img_url in all_img_urls_in_page:
            print(f'going to url: {img_url}')
            yield response.follow(img_url, callback=self.parse_single) 

        next_page_link = response.xpath("//div[@class='pagination']/a[normalize-space(text())='Next »']/@href").get()

        if next_page_link:
            next_page_url = urljoin(response.url, next_page_link)
            yield response.follow(next_page_url, callback=self.parse)

    def closed(self, reason):
        with open("wpw_imgs.txt", "w") as f:
            f.write("\n".join(self.download_links))


