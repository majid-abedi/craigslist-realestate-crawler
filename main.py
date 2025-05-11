from config import CITY
from crawler import LinkCrawler, DataCrawler, ImageDownloader

def crawl_links():
    try:
        link_crawler = LinkCrawler(CITY)
        link_crawler.start(save=True)
    except FileNotFoundError:
        print('**** Advertisement_Link NOT Found ****')
        print('*** RUN Crawl_Links to CREATE This ***')
    except ConnectionResetError:
        print('*** Connection ERROR ***')

def crawl_data():
    try:
        data_crawler = DataCrawler()
        data_crawler.start(save=True)
    except FileNotFoundError:
        print('**** No Data Found ****')
        print('*** RUN Crawl_Links First ***')
    except ConnectionResetError:
        print('*** Connection ERROR ***')

def download_images():
    try:
        image_downloader = ImageDownloader()
        image_downloader.start()
    except FileNotFoundError:
        print('**** No Images to Download ****')
    except ConnectionResetError:
        print('*** Connection ERROR ***')

def main():
    print('1. Crawl Links')
    print('2. Crawl Data')
    print('3. Download Image')

    try:
        choice = input("Enter Number of Choice: ")

        if choice == '1':
            crawl_links()
        elif choice == '2':
            crawl_data()
        elif choice == '3':
            download_images()
        else:
            print("Your Input Is NOT Valid")

    except KeyboardInterrupt:
        print('*** You Have CANCELED Crawling ***')
    except Exception as e:
        print(f'*** Unexpected Error: {e} ***')

if __name__ == '__main__':
    main()