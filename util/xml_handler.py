import os
import time
import xml.etree.ElementTree as ET

def get_xml_str(path: str):
    if not os.path.isfile(path):
        return False, f"文件不存在: {path}"
    with open(path, mode="r", encoding="utf-8") as f:
        data = f.read()

    return True, data


def xml_parser_children(node, result=None):
    if result is None:
        result = []

    for i, child in enumerate(node, 0):
        one_data = {"tag": child.tag, "attrib": child.attrib, "text": child.text}
        # print(one_data)
        if child.tag in ("Item", "ItemList"):
            result.append(one_data)
        if child.tag == "ItemList":
            result[-1].setdefault(child.tag, [])
            xml_parser_children(child, result[-1][child.tag])
        else:
            pass

    return result


def xml_parser(xml_data: str):
    root = ET.fromstring(xml_data)
    result = xml_parser_children(root)

    print(result)

    return result

def demo():
    xml_path = r"D:\tmp\config.xml"
    ret, xml_data = get_xml_str(xml_path)
    if not ret:
        print(f"error:{xml_data}")
        return

    xml_parser(xml_data)



if __name__ == '__main__':
    demo()