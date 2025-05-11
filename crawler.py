import requests
from abc import ABC, abstractmethod
from bs4 import BeautifulSoup
from config import BASE_URL, STORAGE_TYPE
from parser import AdvertisementPageParser
from storage import MongoStorage, FileStorage
import logging


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class BaseClass(ABC):

    def __init__(self):
        self.storage = self.__set_storage()

    @staticmethod
    def __set_storage():
        if STORAGE_TYPE == 'mongo':
            return MongoStorage()
        return FileStorage()

    @abstractmethod
    def start(self, save=False):
        pass

    @abstractmethod
    def store(self, data, filename=None):
        pass

    @staticmethod
    def get(url):
        try:
            response = requests.get(url)
            response.raise_for_status()
            logging.info(f'Successfully fetched data from {url}')
            return response
        except requests.ConnectionError:
            logging.error(f'Failed to connect to {url}')
            return None
        except requests.Timeout:
            logging.error(f'Timeout occurred while connecting to {url}')
            return None
        except requests.RequestException as e:
            logging.error(f'An unexpected error occurred while connecting to {url}: {e}')
            return None


class LinkCrawler(BaseClass):
    def __init__(self, cities, link=BASE_URL):
        self.cities = cities
        self.link = link
        super().__init__()

    @staticmethod
    def find_link(html_text):
        try:
            soup = BeautifulSoup(html_text, 'html.parser')
            response = soup.find_all('a')
            return response
        except Exception as e:
            logging.error(f'Error parsing HTML: {e}')
            return []

    def crawl_city(self, url):
        try:
            response = self.get(url)
            if not response:
                logging.error(f'No response received from {url}')
                return []

            links_city = self.find_link(response.text)
            response_links = [
                link.get('href') for link in links_city
                if link.get('href') not in ['#', '/']
            ]
            logging.info(f'Found {len(response_links)} links in {url}')
            return response_links
        except Exception as e:
            logging.error(f'Error while crawling city {url}: {e}')
            return []

    def start(self, save=False):
        try:
            adv_list = []
            for city in self.cities:
                links = self.crawl_city(self.link.format(city))
                adv_list.extend(links)
                logging.info(f'{city} total: {len(links)}')
                if save:
                    self.store([{'url': li, 'flag': False} for li in adv_list])
        except Exception as e:
            logging.error(f'Error in start method: {e}')

    def store(self, data, *args):
        try:
            self.storage.store(data, 'Advertisement_Link')
            logging.info('Data successfully stored')
        except Exception as e:
            logging.error(f'Error storing data: {e}')


class DataCrawler(BaseClass):
    def __init__(self):
        super().__init__()
        self.links = self.__load_links()
        self.parser = AdvertisementPageParser()

    def __load_links(self):
        try:
            links = list(self.storage.load('Advertisement_Link', {'flag': False}))
            logging.info(f'Loaded {len(links)} links for crawling.')
            return links
        except Exception as e:
            logging.error(f'Error loading links from storage: {e}')
            return []

    def start(self, save=False):
        try:
            for link in self.links:
                response = self.get(link['url'])
                if not response:
                    logging.warning(f'No response for URL: {link["url"]}')
                    continue

                if link['flag'] is False:
                    try:
                        data = self.parser.parse(response.text)
                        if data and data['post_id']:
                            if save:
                                self.store(data, data['post_id'])
                                self.storage.update_flag(link)
                                logging.info(f'Successfully crawled and stored data for {link["url"]}')
                        else:
                            logging.warning(f'Invalid data or missing post_id for {link["url"]}')
                            self.storage.delete_obsolete(link)

                    except Exception as e:
                        logging.error(f'Error parsing data from {link["url"]}: {e}')
        except Exception as e:
            logging.error(f'Error during data crawling: {e}')

        try:
            self.storage.update_advlink()
            logging.info('Advertisement links updated successfully.')
        except Exception as e:
            logging.error(f'Error updating advertisement links: {e}')

    def store(self, data, filename='NONE NAME'):
        try:
            self.storage.store(data, 'Advertisement_Data')
            logging.info(f'Data stored successfully with filename: {filename}')
        except Exception as e:
            logging.error(f'Error storing data: {e}')


class ImageDownloader(BaseClass):

    def __init__(self):
        super().__init__()
        self.advertisement = self.__load_advertisement()

    def __load_advertisement(self):
        try:
            ads = self.storage.load('Advertisement_Data')
            logging.info(f'Loaded {len(ads)} advertisements for image downloading.')
            return ads
        except Exception as e:
            logging.error(f'Error loading advertisements from storage: {e}')
            return []

    @staticmethod
    def get(url):
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            logging.error(f'Failed to download image from {url}: {e}')
            return None

    def start(self, save=True):
        try:
            for adv in self.advertisement:
                counter = 1
                for image in adv.get('images', []):
                    response = self.get(image['url'])
                    if response:
                        if save:
                            self.store(response, adv['post_id'], counter)
                        counter += 1
                    else:
                        logging.warning(f'Failed to retrieve image {counter} for advertisement {adv["post_id"]}')
        except Exception as e:
            logging.error(f'Error during image downloading: {e}')

    def store(self, data, adv_id, img_number):
        try:
            filename = f'{adv_id}-{img_number}'
            saved = self.save_to_disk(data, filename)
            if saved:
                logging.info(f'Image {filename} saved successfully.')
            else:
                logging.error(f'Failed to save image {filename}.')
        except Exception as e:
            logging.error(f'Error while storing image {adv_id}-{img_number}: {e}')

    @staticmethod
    def save_to_disk(data, filename):
        try:
            with open(f'data/image/{filename}.jpg', 'wb') as f:
                for chunk in data.iter_content(1024):
                    f.write(chunk)
            logging.info(f'Image {filename} saved to disk.')
            return True
        except Exception as e:
            logging.error(f'Error saving image {filename} to disk: {e}')
            return False
