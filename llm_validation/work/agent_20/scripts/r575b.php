<?php
$x = new DOMDocument();
$x->loadXML('<?xml version="1.0"?><!DOCTYPE root [<!ENTITY e "v">]><root/>');
$r = $x->createEntityReference('undeclared_name');
var_dump(get_class($r));
$x->documentElement->setAttribute('a','prefix &e; suffix');
echo $x->saveXML();
