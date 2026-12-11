from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest

from chapter_catalogue import chapter_description, load_catalogue

ROOT=Path(__file__).resolve().parent


class LessonHead(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title=[]
        self.meta={}
        self.in_title=False
        self.in_schema=False
        self.schema=[]

    def handle_starttag(self, tag, attrs):
        info=dict(attrs)
        if tag=="meta":
            key=info.get("name") or info.get("property")
            if key in {"description","og:description","og:title"}:
                self.meta.setdefault(key,[]).append(info.get("content"))
        elif tag=="title":
            self.in_title=True
        elif tag=="script" and info.get("type")=="application/ld+json":
            self.in_schema=True

    def handle_endtag(self,tag):
        if tag=="title":
            self.in_title=False
        elif tag=="script":
            self.in_schema=False

    def handle_data(self,data):
        if self.in_title:
            self.title.append(data)
        elif self.in_schema:
            self.schema.append(json.loads(data))


class PublishedMetadata(unittest.TestCase):
    def test_approved_lesson_frontmatter_matches_all_public_surfaces(self):
        records, _, _, paths=load_catalogue(ROOT/"vault")
        seen=set()
        count=0
        for id,record in records.items():
            if record.get("extra"):
                continue
            with self.subTest(id=id):
                raw=paths[id].read_text(encoding="utf-8-sig")
                front=raw[4:].split("\n---\n",1)[0]
                description=chapter_description(front,id)
                self.assertTrue(description)
                self.assertNotIn(description,seen)
                seen.add(description)
                self.assertEqual(len(re.findall(r"(?m)^открывает:",front)),1)
                head=LessonHead()
                head.feed((ROOT/"site"/"read"/(id+".html")).read_text(encoding="utf-8").split("</head>",1)[0])
                self.assertEqual(head.meta["description"],[description])
                self.assertEqual(head.meta["og:description"],[description])
                self.assertEqual(head.meta["og:title"],[record["title"]])
                self.assertTrue("".join(head.title).startswith(record["title"]+" — "))
                lesson=next(item for item in head.schema if "LearningResource" in item["@type"])
                self.assertEqual(lesson["description"],description)
                self.assertEqual(lesson["name"],record["title"])
                count+=1
        self.assertEqual(count,324)


if __name__=="__main__":
    unittest.main()
