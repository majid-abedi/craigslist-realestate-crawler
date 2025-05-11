from bs4 import BeautifulSoup


class AdvertisementPageParser:

    def __init__(self):
        self.soup = None

    @property
    def post_id(self):
        post_id_tag = self.soup.select_one('body > section > section > section > div.postinginfos > p:nth-child(1)')
        if post_id_tag:
            return post_id_tag.text.replace('post id: ', '')
        else:
            return None

    @property
    def title(self):
        title_tag = self.soup.find('span', attrs={'id': 'titletextonly'})
        if title_tag:
            return title_tag.text
        else:
            return None

    @property
    def price(self):
        price_tag = self.soup.find('span', attrs={'class': 'price'})
        if price_tag:
            return price_tag.text
        else:
            return None

    @property
    def housing(self):
        housing_tag = self.soup.find('span', attrs={'class': 'housing'})
        if housing_tag:
            return housing_tag.text.replace('/ ', '')
        else:
            return None

    @property
    def body(self):
        body_tag = self.soup.find('section', attrs={'id': 'postingbody'})

        if body_tag:
            return body_tag.text
        else:
            return None

    @property
    def images(self):
        images_list = self.soup.find_all('img')
        images_sources = set([img.attrs['src'].replace('50x50c', '600x450') for img in images_list])
        return [{"url": src, 'flag': False} for src in images_sources]

    def parse(self, html_data):
        self.soup = BeautifulSoup(html_data, 'html.parser')
        data = {'post_id': self.post_id, 'title': self.title, 'price': self.price,
                'housing': self.housing, 'body': self.body, 'images': self.images}
        return data
