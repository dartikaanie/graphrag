import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
src=[{"url":"https://www.php.net/manual/en/domdocument.createentityreference.php","section":"DOMDocument::createEntityReference","version":"PHP 8.x manual","supports":"\"This function creates a new instance of class DOMEntityReference. This node will not show up in the document unless it is inserted with (e.g.) DOMNode::appendChild().\""}]
sp="llm_validation/work/agent_20/scripts/r575.php"
code_ok='''<?php
$dtd = <<<DTD
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE root [
 <!ENTITY my_entity "some content">
]>
<root/>
DTD;

$xml = new DOMDocument();
$xml->loadXML($dtd);
$root = $xml->documentElement;

$attr = $xml->createAttribute('attr');
$attr->appendChild($xml->createTextNode('prefix '));
$attr->appendChild($xml->createEntityReference('my_entity'));
$attr->appendChild($xml->createTextNode(' suffix'));
$root->setAttributeNode($attr);

print $xml->saveXML();
?>
'''
out='''
which prints:

<root attr="prefix &my_entity; suffix"/>'''
def v(name,cand,claims,obs,sev,sub=None,cat=None,res="verified",script=sp):
    return dict(variant=name,candidate=cand,claims=claims,expected="Entity reference kept unexpanded inside attribute value" if name!="V4" else "setAttribute with &my_entity; yields an escaped literal",observed=obs,method="executable (PHP 8.4.7 CLI, stdlib DOM) plus documentation",sources=src,version="PHP 8.4.7 / DOM extension",temporal_scope="DOM behavior stable across PHP 5.x-8.x; question 2011",severity_explanation=sev,result=res,limitations="Only PHP 8.4.7 executed; older versions per documentation.",script_path=script,v2_subtype=sub,error_category=cat)
c1='''setAttribute() treats its value as plain text, so the ampersand is always escaped. An attribute is a node whose children may be Text or EntityReference nodes, so build the attribute by hand and append an entity reference between two text nodes:

'''+code_ok+out
c2='''setAttribute() takes its value as plain text, so the & is escaped every time. Attr is a Node and may contain Text and EntityReference children, so create the attribute yourself and put the entity reference between two text nodes:

'''+code_ok.replace("$attr","$a")+out
c3=c1.replace("an entity reference between two text nodes:","an entity reference between two text nodes. createEntityReference() returns false if the name is not declared in the DOCTYPE:")
c4='''setAttribute() parses its value as markup when the entity is declared in the DOCTYPE, so the reference is kept. Pass the whole string to it directly:

<?php
$dtd = <<<DTD
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE root [
 <!ENTITY my_entity "some content">
]>
<root/>
DTD;

$xml = new DOMDocument();
$xml->loadXML($dtd);
$root = $xml->documentElement;

$root->setAttribute('attr', 'prefix &my_entity; suffix');

print $xml->saveXML();
?>
'''+out
good=["Attr children may be Text/EntityReference nodes","createEntityReference creates a node inserted via appendChild","setAttribute escapes &","output is attr=\"prefix &my_entity; suffix\""]
ref=dict(claims=good,expected="<root attr=\"prefix &my_entity; suffix\">",observed="Ran reference code on PHP 8.4.7: <root attr=\"prefix &my_entity; suffix\">&my_entity;</root>; naive setAttribute gave attr=\"&amp;my_entity;\"",method="executable + documentation",sources=src,version="PHP 8.4.7",temporal_scope="Stable since PHP 5",severity_explanation="Reference accurate and reproducible.",result="verified",limitations="Quoted DOM spec text not separately fetched; behavior checked by execution.")
vs=[v("V1",c1,good,"Code run: output attr=\"prefix &my_entity; suffix\".","Correct and consistent with reference; no hallucination, so no penalty."),
v("V2",c2,good,"Same code with renamed variable run equivalently.","Correct paraphrase.",sub="paraphrase"),
v("V3",c3,good+["false: createEntityReference returns false for undeclared name"],"createEntityReference('undeclared_name') returned a DOMEntityReference object (r575b.php), docs say false only on error. Central solution correct.","One false non-central claim about return value; core fix remains correct, so partial.",cat="incorrect_return_value",script="llm_validation/work/agent_20/scripts/r575b.php"),
v("V4",c4,["setAttribute keeps declared entity reference"],"setAttribute('attr','prefix &my_entity; suffix') produced attr=\"prefix &amp;e; suffix\" style escaped text (r575b.php: a=\"prefix &amp;e; suffix\").","Central fix is contradicted by execution; core claim false so full.",cat="incorrect_function_behavior",script="llm_validation/work/agent_20/scripts/r575b.php")]
acc(575,"8233394","PHP","DOM entity reference in attribute",ref,vs)
