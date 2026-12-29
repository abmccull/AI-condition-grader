import json
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import requests
from ebaysdk.finding import Connection
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mintcondition.crop import crop_label_from_top

"""
Download a dataset of expert-graded cards from the Ebay API.
You will need to acquire your own API keys and add them to find_cards()
"""

def find_cards():
    """
    List a large number of professionally-graded cards from Ebay.

    Parameters:
    -------
    None

    Returns:
    --------
    None

    Populates the data/page_jsons directory with 100 pages (10,000 total cards)
    for each of the 10 PSA grades. Each page is represented as a pickled JSON object,
    example psa_grade_1_page_1.pkl.

    These pages should then be used to acquire the images associated with each card, as well
    as to provide a unique identifier for each image and a label. 

    Labels are acquired by searching for key terms, e.g. "PSA 9" returns cards graded 9/10 by experts
    """

    # Connect to Ebay API. TODO: add your own API keys.
    client_id = ""  # TODO: add your own eBay App ID. Never commit real keys.
    api = Connection(appid=client_id, config_file=None)

    # Downlaod Pages of Ebay API data for each grade.
    grades = range(1, 11) # By default, get data for grades 1, 2, .... 10. 
    for grade in grades:
        for page_num in range(1, 100):

            # get data.
            # note: by default we search for baseball cards only, but this can be expanded, 
            # try e.g. "basketball cards", etc.
            # note that some items do not have large enough images available ("PictureURLLarge") and are ignored.
            params = {
             "categoryName": "Baseball Cards",
             "keywords" : f"psa {grade}",
             "paginationInput" : 
                    {
                        "entriesPerPage" : 100, # max 100.
                        "pageNumber" : page_num 
                    },
             "outputSelector" : "PictureURLLarge" # important: if not selected, returned images are too small. 
             }
            response = api.execute("findItemsAdvanced", params)
            j = response.json()

            # save
            of_p = f"psa_grade_{grade}_page_{page_num}.pkl"
            of_p = os.path.join("page_jsons", of_p)
            print(of_p)
            with open(of_p, "wb") as of:
                pickle.dump(j, of)

def download_images():
    """
    Download the images associated with individual ebay acutions, acquired by find_cards()

    Parameters:
    ------
    None

    Returns:
    -------
    None

    Populates imgs/ directory with the images associated with ebay auctions.
    """

    # Iterate over json files containing lists of Ebay items, from find_images() method.
    for page_num in range(1, 100):
        for grade in range(1, 11):

            # Load appropriate json file.
            in_p = f"page_jsons/psa_grade_{grade}_page_{page_num}.pkl"
            j = pickle.load(open(in_p, "rb"))
            j = json.loads(j)
            print(j.keys())

            # Get data.
            items = j["searchResult"]["item"] # json[] length 100.
            for idx, item in enumerate(items):

                try: 

                    # Get picture URL. 
                    # Note that this will fail on some items because only a small "thumbnail" picture is available.
                    # This is a desirable behavior: in pilot experiments, it was difficult for the model to learn from smaller images.
                    url = item["pictureURLLarge"]

                    # Download image.
                    of_p = f"imgs/grade_{grade}_page_{page_num}_id_{idx}.jpg"
                    res = requests.get(url).content
                    print(of_p)

                    # Write image to file.
                    with open(of_p, "wb") as of:
                        of.write(res)

                    # Sleep for a small period to be nice.
                    time.sleep(0.25)

                except Exception as e: 
                    # Expected exceptions will occur when a large image (pictureURLLarge) is available. 

                    print(e)
                    time.sleep(0.25)


def auto_crop_images():
    """
    The images have a grade at the top; automatically remove the grade.

    Parameters:
    -------
    None

    Returns:
    --------
    None

    Automatically crops each image in imgs/ directory, populating cropped_imgs/ directory.
    The current method is something of a hack that works extremely well:
        1. Crop top 1/3 off of each image.  
        2. Only retain image if height is still > width.

    This works well because:
        -- Effectively removes nearly all number grades.
        -- Effectively removes bulk lots containing many cards, which typically have width > height after cropping and are thus rejected.

    A useful extension to this method would use contour detection to find and remove the red box (with white inside) containing the grade.
    """

    # Iterate over downloaded images in the imgs/ directory.
    counter = 0   
    n = len(os.listdir("imgs"))
    for fname in os.listdir("imgs"):

        try:

            # Counter.
            counter += 1
            if counter % 100 == 0:
                print(f"{counter}/{n}")

            # Get grade, and skip if not a legal grade.
            grade = fname.split("_")[1]
            legal_grades = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"]
            if grade not in legal_grades: # not expected to occur...just for safety.
                continue 

            # Load image as numpy array.
            p = os.path.join("imgs", fname)
            img = Image.open(p).convert("RGB")
            img = np.array(img)

            cropped = crop_label_from_top(img)

            of_p = os.path.join("cropped_imgs", fname)
            PIL_img = Image.fromarray(cropped)
            PIL_img.save(of_p)

        except Exception as e:

            print(e)

if __name__ == "__main__":
    # find_cards()
    # download_images()
    # auto_crop_images()
    pass
