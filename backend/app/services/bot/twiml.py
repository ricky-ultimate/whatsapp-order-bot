import xml.etree.ElementTree as ET


def twiml_response(message: str) -> str:
    root = ET.Element("Response")
    msg = ET.SubElement(root, "Message")
    msg.text = message
    return '<?xml version="1.0" encoding="UTF-8"?>' + ET.tostring(root, encoding="unicode")
