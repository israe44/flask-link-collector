import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify, request

app = Flask(__name__)

def fetch_metadata(url):
    try:
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")

        title = "No title"
        if soup.title and soup.title.string:
            title = soup.title.string.strip()

        description = ""
        meta = soup.find("meta", attrs={"name": "description"})
        if meta and meta.get("content"):
            description = meta.get("content").strip()

        return (title, description)  
    except Exception as e:
        print("fetch_metadata error:", e)  # shows the real error in terminal
        return ("Unknown title", "")       #  still returns 2 values

    
links = []
@app.route("/health")  
def health():
    return jsonify({  
#jsonify turns a Python dict into proper JSON response
        "status": "ok",
        "message": "Link Collector API is running !"
    })

#GET : list all saved links
@app.route("/links", methods = ["GET"])
def get_links():
    return jsonify({
        "count": len(links),
        "links": links
    })

#POST: add a new link
@app.route("/links", methods=["POST"])
def add_link():
    data = request.get_json() #reads the JSON body sent by the client

    if not data or "url" not in data:
        return jsonify({"error": "Missing 'url' in JSON body"}), 400 #if the 'url' is missing it's gona return an error with status 400
    url = data ["url"]
    title, description = fetch_metadata(url)
    link_data = {
        "url": url,
        "title": title,
        "description": description
    }

    links.append(link_data)

    return jsonify ({
        "message": "Link saved",
        "saved": {"url": url},
        "count": len(links)
    }), 201

#return 201 means 'created'
if __name__ == "__main__":
    app.run(debug=True)