
# Craigslist Real Estate Crawler

## 📜 Description
This project is a web crawler designed to extract real estate listings from the Craigslist website. 
It connects to `craigslist.org`, navigates to the real estate section based on specified cities, 
and collects all available listing information. The collected data can be stored in two ways:
1. As a JSON file
2. In a MongoDB database

## 💡 Features
- Crawls the real estate section of Craigslist
- Supports multiple cities specified by the user
- Stores data either in a JSON file or a MongoDB database
- Configurable via a simple configuration file

## 🛠️ Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/majid-abedi/craigslist-realestate-crawler.git
   cd craigslist-realestate-crawler
   ```
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up MongoDB (if using database storage):
   - Ensure MongoDB is installed and running on your system.

## 🚀 Usage
Run the crawler with the following command:
```bash
python main.py
```
Specify cities and storage method in the configuration file (`config.py`).

### Example Configuration (config.py):
```python
CITIES = ["newyork", "losangeles", "chicago"]
STORAGE_METHOD = "mongo"  # Options: "mongo" or "json"
```

## 📂 Project Structure
- `config.py`: Configuration settings
- `main.py`: Entry point of the application
- `crawler.py`: Crawling and data extraction logic
- `parser.py`: Data parsing and formatting
- `storage.py`: Handles data storage (MongoDB or JSON file)
- `mongo.py`: MongoDB connection and operations
- `data/`: Directory for saving JSON files

## 📝 Example Output
- Data saved as `listings.json` or directly into the MongoDB database.

## ⚠️ Important Notes
- Make sure to update the MongoDB credentials in the configuration file if using the database option.
- Check the Craigslist website terms and conditions before crawling.

## 🧑‍💻 Contributing
Feel free to submit issues or contribute to the project via pull requests.

## 📝 License
MIT License
