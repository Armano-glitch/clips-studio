"""Week 1 scripts (Files 002-008). Writes each video's story.json.

Each entry: folder, output name, paragraphs (text + shot), and post details.
Shots name images saved by commons.py (assets/img01.jpg ...).
"""

import json
from pathlib import Path

VIDEOS = Path(__file__).parent.parent / "videos"
TAGS = ["untold archive", "history", "unsolved mysteries", "dark history", "history facts"]
FOOTER = "\n\nFollow for a new untold story every day.\n\n#history #mystery #unsolved #darkhistory #shorts"


def P(text, img, mode="fit", zoom="in", focus=None):
    d = {"text": text, "image": f"assets/{img}", "mode": mode, "zoom": zoom}
    if focus:
        d["focus"] = focus
    return d


STORIES = {
    "002-roanoke": {
        "output": "roanoke.mp4",
        "paragraphs": [
            P("In 1590, a man returned to his colony in America... and found it completely empty.", "img01.jpg", "cover", "in", [0.5, 0.5]),
            P("John White had left more than a hundred settlers on Roanoke Island.", "img02.jpg"),
            P("Among them was his granddaughter, Virginia Dare. The first English child born in the Americas.", "img07.jpg", "cover", "in", [0.25, 0.5]),
            P("War with Spain kept him away for three years.", "img05.jpg", zoom="out"),
            P("When he finally returned, the houses had been taken down. No bodies. No graves.", "img03.jpg"),
            P("Just one word, carved into a wooden post. Croatoan.", "img01.jpg", "cover", "in", [0.12, 0.5]),
            P("The settlers had promised to carve a cross if they ever left in danger. There was no cross.", "img06.jpg"),
            P("A storm stopped White from searching any further. He never saw any of them again.", "img04.jpg", zoom="out"),
            P("So where did they go?", "img01.jpg", "cover", "out", [0.5, 0.5]),
        ],
        "post": {
            "youtube_title": "An Entire Colony Vanished. One Word Was Left Behind 🕯️ #shorts",
            "caption": "In 1590, John White returned to Roanoke and found his colony gone. Only one word was left: CROATOAN. Where did they go? 🕯️\n\n#history #mystery #roanoke #lostcolony #unsolvedmysteries #darkhistory",
            "description": "In 1590, John White returned to the Roanoke colony to find more than a hundred settlers, including his granddaughter Virginia Dare, gone. The only clue was the word CROATOAN carved into a post.\n\nSources: John White's 1590 account; National Park Service, Fort Raleigh National Historic Site. Images: public domain, via Wikimedia Commons.",
            "tags": ["roanoke", "lost colony", "croatoan", "virginia dare"],
        },
    },
    "003-voynich": {
        "output": "voynich.mp4",
        "paragraphs": [
            P("This book is around six hundred years old... and no one on Earth can read it.", "img04.jpg", "cover", "in", [0.5, 0.35]),
            P("It's called the Voynich manuscript.", "img08.jpg"),
            P("About two hundred and forty pages, written in a script that matches no known language.", "img05.jpg", "cover", "in", [0.5, 0.3]),
            P("It's full of drawings of plants that don't seem to exist.", "img01.jpg"),
            P("Strange star charts. And pools of bathing figures connected by tubes.", "img02.jpg", zoom="out"),
            P("Scientists have dated its pages to the early fourteen hundreds.", "img06.jpg"),
            P("Some of the best codebreakers of the twentieth century tried to crack it. Every one of them failed.", "img07.jpg"),
            P("Is it a lost language? A secret code? Or an elaborate hoax?", "img03.jpg", "cover", "in", [0.5, 0.4]),
            P("What do you think it says?", "img04.jpg", "cover", "out", [0.5, 0.35]),
        ],
        "post": {
            "youtube_title": "The 600-Year-Old Book Nobody Can Read 🕯️ #shorts",
            "caption": "The Voynich manuscript is around 600 years old, and no one has ever been able to read it. What do you think it says? 🕯️\n\n#history #mystery #voynichmanuscript #unsolvedmysteries #darkhistory",
            "description": "The Voynich manuscript: roughly 240 pages in an unknown script, full of unidentified plants and strange diagrams. Its vellum has been carbon-dated to the early 1400s, and no one has ever deciphered it.\n\nSources: Beinecke Rare Book & Manuscript Library, Yale University (MS 408). Images: public domain, via Wikimedia Commons.",
            "tags": ["voynich manuscript", "unsolved code", "mystery book"],
        },
    },
    "004-dancing-plague": {
        "output": "dancing-plague.mp4",
        "paragraphs": [
            P("In July 1518, a woman stepped into a street in Strasbourg... and started to dance.", "img02.jpg", "cover", "in", [0.5, 0.4]),
            P("She didn't stop. Not for hours. Not for days.", "img01.jpg"),
            P("Within weeks, dozens of people had joined her. Some reports say hundreds.", "img01.jpg", "cover", "out", [0.5, 0.55]),
            P("The city's leaders decided the cure was... more dancing. They hired musicians and built a stage.", "img04.jpg"),
            P("It only made things worse. Some accounts say dancers collapsed from exhaustion.", "img02.jpg", "cover", "in", [0.5, 0.7]),
            P("In the end, the city banned public dancing, and sent the dancers to a shrine to pray for a cure.", "img03.jpg"),
            P("Was it poison? Mass hysteria? Or something else?", "img04.jpg", "cover", "in", [0.5, 0.35]),
            P("Five hundred years later, no one knows for sure.", "img01.jpg", "cover", "out", [0.5, 0.45]),
        ],
        "post": {
            "youtube_title": "The Plague That Made People Dance 🕯️ #shorts",
            "caption": "In 1518, a woman in Strasbourg started dancing and couldn't stop. Within weeks, dozens had joined her. What caused it? 🕯️\n\n#history #mystery #dancingplague #strasbourg #unsolvedmysteries #darkhistory",
            "description": "The dancing plague of 1518: in Strasbourg, a woman began dancing in the street and dozens, by some accounts hundreds, followed. The city hired musicians, then banned dancing and sent the dancers to a shrine of St Vitus.\n\nSources: Strasbourg city records of 1518; John Waller, A Time to Dance, a Time to Die (2008). Images: public domain / CC0, via Wikimedia Commons.",
            "tags": ["dancing plague", "1518", "strasbourg", "mass hysteria"],
        },
    },
    "005-kaspar-hauser": {
        "output": "kaspar-hauser.mp4",
        "paragraphs": [
            P("In 1828, a teenage boy appeared in the streets of Nuremberg... holding a letter, and barely able to speak.", "img01.jpg"),
            P("His name was Kaspar Hauser.", "img03.jpg"),
            P("He later said he'd spent his whole life locked in a dark cell, with only bread and water.", "img04.jpg"),
            P("And he never once saw the face of the man who kept him there.", "img04.jpg", "cover", "in", [0.5, 0.3]),
            P("Rumours spread that he was a lost prince, hidden away as a baby.", "img05.jpg"),
            P("Five years later, he staggered home with a stab wound to the chest. He said a stranger had lured him into a park.", "img06.jpg"),
            P("Three days later, he was dead.", "img07.jpg", zoom="out"),
            P("Who was Kaspar Hauser? And who wanted him gone?", "img03.jpg", "cover", "in", [0.5, 0.3]),
        ],
        "post": {
            "youtube_title": "The Boy Who Came Out of Nowhere 🕯️ #shorts",
            "caption": "In 1828, a boy appeared in Nuremberg who said he'd spent his whole life in a dark cell. Five years later, he was stabbed. Who was Kaspar Hauser? 🕯️\n\n#history #mystery #kasparhauser #unsolvedmysteries #darkhistory",
            "description": "Kaspar Hauser appeared in Nuremberg in 1828, claiming he had been kept alone in a dark cell all his life. Rumoured to be a lost prince of Baden, he died of a stab wound in Ansbach in December 1833.\n\nSources: Anselm von Feuerbach's 1832 account; contemporary Ansbach reports. Images: public domain, via Wikimedia Commons.",
            "tags": ["kaspar hauser", "nuremberg", "lost prince"],
        },
    },
    "006-princes-in-the-tower": {
        "output": "princes-in-the-tower.mp4",
        "paragraphs": [
            P("In 1483, two young princes were taken into the Tower of London... and never came out.", "img01.jpg", "cover", "in", [0.5, 0.35]),
            P("Edward was twelve, and about to be crowned king. His brother Richard was nine.", "img03.jpg"),
            P("Their uncle said they were there for their own safety.", "img05.jpg"),
            P("Weeks later, the boys were declared illegitimate, and their uncle took the crown as King Richard the Third.", "img04.jpg"),
            P("The princes were seen less and less. Then, not at all.", "img02.jpg", zoom="out"),
            P("Almost two hundred years later, workmen found the bones of two children buried beneath a staircase in the Tower.", "img06.jpg"),
            P("Those bones have never been DNA tested.", "img02.jpg", "cover", "in", [0.5, 0.4]),
            P("So what really happened to the princes in the Tower?", "img01.jpg", "cover", "out", [0.5, 0.35]),
        ],
        "post": {
            "youtube_title": "Two Princes Entered the Tower. They Never Came Out 🕯️ #shorts",
            "caption": "In 1483, two young princes were taken into the Tower of London and never seen again. What happened to them? 🕯️\n\n#history #mystery #princesinthetower #richardiii #unsolvedmysteries #darkhistory",
            "description": "In 1483, Edward V (12) and his brother Richard (9) were lodged in the Tower of London by their uncle, who became Richard III. They were never seen again. In 1674, the bones of two children were found beneath a staircase in the Tower.\n\nSources: Historic Royal Palaces; Westminster Abbey. Images: public domain, via Wikimedia Commons.",
            "tags": ["princes in the tower", "richard iii", "tower of london", "edward v"],
        },
    },
    "007-tunguska": {
        "output": "tunguska.mp4",
        "paragraphs": [
            P("On the morning of June 30th, 1908, something exploded over Siberia.", "img04.jpg", "cover", "in", [0.5, 0.5]),
            P("The blast flattened around eighty million trees, across more than two thousand square kilometres.", "img01.jpg", "cover", "in", [0.5, 0.5]),
            P("A man sixty kilometres away was thrown from his chair. Windows shattered even further away.", "img03.jpg"),
            P("It was hundreds of times more powerful than the bomb dropped on Hiroshima.", "img02.jpg", "cover", "out", [0.5, 0.5]),
            P("But when scientists finally reached the site, almost twenty years later... there was no crater.", "img05.jpg"),
            P("Most scientists believe a space rock exploded in the air. But no large piece of it has ever been found.", "img06.jpg"),
            P("So what really hit Tunguska?", "img01.jpg", "cover", "out", [0.5, 0.5]),
        ],
        "post": {
            "youtube_title": "The Explosion That Flattened 80 Million Trees 🕯️ #shorts",
            "caption": "In 1908, something exploded over Siberia and flattened 80 million trees. But there was no crater. What hit Tunguska? 🕯️\n\n#history #mystery #tunguska #siberia #unsolvedmysteries #darkhistory",
            "description": "The Tunguska event: on 30 June 1908, an explosion over Siberia flattened around 80 million trees across more than 2,000 square kilometres. Leonid Kulik's 1927 expedition found no impact crater.\n\nSources: NASA Earth Observatory; Russian Academy of Sciences. Images: public domain, via Wikimedia Commons.",
            "tags": ["tunguska", "tunguska event", "siberia 1908", "asteroid"],
        },
    },
    "008-franklin": {
        "output": "franklin.mp4",
        "paragraphs": [
            P("In 1845, two of the most advanced ships in the world sailed into the Arctic... with one hundred and twenty-nine men on board.", "img01.jpg", "cover", "in", [0.5, 0.5]),
            P("Sir John Franklin was searching for the Northwest Passage.", "img03.jpg"),
            P("Whalers spotted the ships that summer. Then... nothing.", "img02.jpg", "cover", "out", [0.5, 0.5]),
            P("Years later, searchers found a note, hidden under a pile of stones.", "img05.jpg"),
            P("Franklin was dead. The ships were trapped in ice. And the survivors were walking south.", "img04.jpg"),
            P("Not one of them made it home.", "img06.jpg"),
            P("The wrecks were only found in 2014 and 2016, at the bottom of the Arctic sea.", "img01.jpg", "cover", "in", [0.5, 0.6]),
            P("What really destroyed the Franklin expedition?", "img02.jpg", "cover", "out", [0.5, 0.5]),
        ],
        "post": {
            "youtube_title": "129 Men Sailed Into the Arctic. None Came Back 🕯️ #shorts",
            "caption": "In 1845, Sir John Franklin sailed into the Arctic with 129 men. None of them came home. What went wrong? 🕯️\n\n#history #mystery #franklinexpedition #arctic #unsolvedmysteries #darkhistory",
            "description": "In 1845, HMS Erebus and HMS Terror sailed to find the Northwest Passage. A note found in 1859 recorded Franklin's death in 1847 and the ships' abandonment in 1848. No one survived. The wrecks were found in 2014 and 2016.\n\nSources: Parks Canada; Royal Museums Greenwich. Images: public domain / CC0, via Wikimedia Commons.",
            "tags": ["franklin expedition", "hms erebus", "hms terror", "northwest passage"],
        },
    },
}


def main():
    for n, (folder, s) in enumerate(STORIES.items(), start=2):
        post = dict(s["post"])
        post["description"] += FOOTER
        post["tags"] = post["tags"] + TAGS
        story = {
            "label": f"Untold Archive · File {n:03d}",
            "output": s["output"],
            "voice": "bm_george",
            "speed": 1.0,
            "paragraphs": s["paragraphs"],
            "post": post,
        }
        d = VIDEOS / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / "story.json").write_text(json.dumps(story, indent=1, ensure_ascii=False))
        print(f"wrote {d / 'story.json'}")


if __name__ == "__main__":
    main()
