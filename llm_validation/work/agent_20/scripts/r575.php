<?php
$dtd = '<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE root [
 <!ENTITY my_entity "some content">
]>
<root/>';
$xml = new DOMDocument();
$xml->loadXML($dtd);
$root = $xml->documentElement;
$entity = $xml->createEntityReference('my_entity');
$a = $xml->createAttribute('attr');
$a->appendChild($xml->createTextNode('prefix '));
$a->appendChild($entity);
$a->appendChild($xml->createTextNode(' suffix'));
$root->setAttributeNode($a);
$root->appendChild($entity->cloneNode());
print $xml->saveXML();
echo "\n--- naive setAttribute:\n";
$x2 = new DOMDocument(); $x2->loadXML($dtd);
$x2->documentElement->setAttribute('attr','&my_entity;');
print $x2->saveXML();
