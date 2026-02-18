import os
from tkinter import *
from ttkthemes import ThemedTk
import os
import re
import base64
import requests
import openai
from tkinter import *
from ttkthemes import ThemedTk
from tkinter import ttk
from PIL import Image, ImageTk

OUTPUT_DIR = "outputs"
client = openai.OpenAI(api_key ='??')
#otan anebasw sto github bgazw api key

window = ThemedTk(theme="breeze")
window.title("AI Image Generator")
window.geometry("600x700")
window.resizable(False, False)
window.configure(bg="#449DD1")

image_paths = []
cIndex = 0
imagePreview = None

def download_image(url, filepath):
    img_data = requests.get(url, timeout=60).content
    with open(filepath, "wb") as f:
        f.write(img_data)


def generate_ideas(user_text, n):
    prompt = (
        f"Generate {n} unique, creative ideas for wallpaper about: {user_text}\n"
        f"Return ONLY a numbered list from 1 to {n}. One idea per line."
    )

    resp = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.9,
    )

    ideas = []
    for line in resp.choices[0].message.content.splitlines():
        line = line.strip()
        line = re.sub(r"^\d+[\).\s-]+", "", line)
        if line:
            ideas.append(line)

    return ideas[:n]

def generate_images_from_ideas2(ideas):
    paths = []
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for i, idea in enumerate(ideas, start=1):
        img = client.images.generate(
            model="gpt-image-1.5",
            prompt=idea,
            size="1024x1024",
            n=1,
            output_format="jpeg",
        )

        filepath = os.path.join(OUTPUT_DIR, f"request_{i}.jpg")

        b64 = img.data[0].b64_json
        image_bytes = base64.b64decode(b64)

        with open(filepath, "wb") as f:
            f.write(image_bytes)

        paths.append(filepath)

    return paths

def showImage(ind):
    global imagePreview

    if not image_paths:
        return

    ind = ind % len(image_paths)

    img = Image.open(image_paths[ind])
    img = img.resize((400, 400), Image.Resampling.LANCZOS)

    imagePreview = ImageTk.PhotoImage(img)
    image_label.config(image=imagePreview)

def nextImg(event=None):
    global cIndex
    if not image_paths:
        return
    cIndex = (cIndex + 1) % len(image_paths)
    showImage(cIndex)

def prevImg(event=None):
    global cIndex
    if not image_paths:
        return
    cIndex = (cIndex - 1) % len(image_paths)
    showImage(cIndex)

def preview_first():
    global cIndex
    if not image_paths:
        return
    cIndex = 0
    showImage(cIndex)

def process():
    global image_paths, cIndex

    user_text = txt1.get().strip()
    if not user_text:
        return

    n = 1 if rb.get() == "Choice1" else 2

    ideas = generate_ideas(user_text, n)
    image_paths = generate_images_from_ideas2(ideas)

    cIndex = 0
    preview_first()

title1 = ttk.Label(window, text="AI Image Generator", background="#449DD1", font=("Impact", 30))
title1.pack()

title2 = ttk.Label(
    window,
    text="An AI Image Generator for 3D printing ideas",
    background="#449DD1",
    font=("Impact", 15),
)
title2.pack()

txt1 = ttk.Entry(window, font=("Impact", 15))
txt1.pack(pady=40)

rb = StringVar(value="Choice5")
rad1 = ttk.Radiobutton(window, text="Short [1 variants]", value="Choice5", variable=rb)
rad1.place(x=150, y=160)

rad2 = ttk.Radiobutton(window, text="Extended [2 variants]", value="Choice15", variable=rb)
rad2.place(x=300, y=160)

btnprev = ttk.Button(window, text="Preview", command=preview_first)
btnprev.place(x=150, y=250)

btnent = ttk.Button(window, text="Enter", command=process)
btnent.place(x=350, y=250)

image_label = ttk.Label(window, background="#449DD1")
image_label.pack(pady=20)

btnPrevImg = ttk.Button(window, text="<< Prev", command=prevImg)
btnPrevImg.place(x=150, y=620)

btnNextImg = ttk.Button(window, text="Next >>", command=nextImg)
btnNextImg.place(x=350, y=620)

window.bind("<Left>", prevImg)
window.bind("<Right>", nextImg)

window.mainloop()