"""Family details from Revit's Part Atom XML (FSP-006).

``Application.ExtractPartAtomFromFamilyFile`` writes an ``.rfa`` family's
category, types, and parameters to an XML file without opening the family.
This module turns that XML into plain data that can be searched, shown in the
details pane, and stored in the per-user family details cache.

Structure observed in Revit 2024 and 2026 (FSP-006 check, 2026-12-30)::

    <entry xmlns="http://www.w3.org/2005/Atom"
           xmlns:A="urn:schemas-autodesk-com:partatom">
      <title>Family name</title>
      <category><term>Detail Items</term>
                <scheme>adsk:revit:grouping</scheme></category>
      <link><A:design-file><A:product-version>2024</A:product-version>
      </A:design-file></link>
      <A:features><A:feature><A:group><A:title>Structural</A:title>
          <Section_Shape displayName="Section Shape" type="system"
                         typeOfParameter="Text">Not Defined</Section_Shape>
      </A:group></A:feature></A:features>
      <A:family type="user"><A:variationCount>11</A:variationCount>
        <A:part type="user"><title>Type name</title>
          <Radius type="custom" typeOfParameter="Length"
                  units="&quot;">5/16"</Radius>
        </A:part>
      </A:family>
    </entry>

Families with a type catalog list the catalog's types as parts, because Revit
reads the ``.txt`` beside the ``.rfa``. Values arrive already formatted for
display, with their units.
"""
import xml.etree.ElementTree as ElementTree

ATOM = '{http://www.w3.org/2005/Atom}'
PART_ATOM = '{urn:schemas-autodesk-com:partatom}'
GROUPING_SCHEME = 'adsk:revit:grouping'


class Parameter(object):
    """One parameter value as Part Atom reports it.

    Attributes:
        name: Display name (``displayName``, or the element name with
            underscores turned into spaces).
        value: Formatted value text, or ''.
        group: Parameter group title for family parameters, else ''.
        data_type: Revit's ``typeOfParameter`` text, such as ``Length``.
        source: ``system`` for built-in parameters, ``custom`` for the
            family's own, or ''.
    """

    def __init__(self, name, value='', group='', data_type='', source=''):
        self.name = name
        self.value = value
        self.group = group
        self.data_type = data_type
        self.source = source

    def to_dict(self):
        return {'name': self.name, 'value': self.value, 'group': self.group,
                'data_type': self.data_type, 'source': self.source}

    @classmethod
    def from_dict(cls, data):
        return cls(data.get('name', ''), data.get('value', ''),
                   data.get('group', ''), data.get('data_type', ''),
                   data.get('source', ''))


class FamilyType(object):
    """One family type with its type parameters."""

    def __init__(self, name, parameters=None):
        self.name = name
        self.parameters = list(parameters or [])

    def to_dict(self):
        return {'name': self.name,
                'parameters': [item.to_dict() for item in self.parameters]}

    @classmethod
    def from_dict(cls, data):
        return cls(data.get('name', ''),
                   [Parameter.from_dict(item)
                    for item in data.get('parameters', [])])


class FamilyDetails(object):
    """Everything Part Atom reports about one family.

    Attributes:
        name: Family name.
        category: Revit category name, or ''.
        product_version: The Revit year that produced the XML, or None.
            This is the running Revit, NOT the family's saved version
            (FSP-006 check, 2026-12-30: older families reported 2026 in
            Revit 2026). Use ``BasicFileInfo`` for the saved version.
        family_parameters: ``Parameter`` objects shared by every type.
        types: ``FamilyType`` objects in file order.
    """

    def __init__(self, name, category='', product_version=None,
                 family_parameters=None, types=None):
        self.name = name
        self.category = category
        self.product_version = product_version
        self.family_parameters = list(family_parameters or [])
        self.types = list(types or [])

    @property
    def type_names(self):
        return [family_type.name for family_type in self.types]

    def search_parameters(self):
        """Parameter names and values for search and filtering.

        Family parameters keep their values. A type parameter keeps its value
        only when every type has the same value; otherwise it is listed by
        name with an empty value, so a search can still find the parameter.

        Returns:
            A dict from parameter name to value text.
        """
        found = {}
        for parameter in self.family_parameters:
            found[parameter.name] = parameter.value
        values = {}
        for family_type in self.types:
            for parameter in family_type.parameters:
                values.setdefault(parameter.name, set()).add(parameter.value)
        for name, seen in values.items():
            if name not in found:
                found[name] = list(seen)[0] if len(seen) == 1 else ''
        return found

    def to_dict(self):
        return {
            'name': self.name,
            'category': self.category,
            'product_version': self.product_version,
            'family_parameters': [item.to_dict()
                                  for item in self.family_parameters],
            'types': [item.to_dict() for item in self.types],
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get('name', ''), data.get('category', ''),
            data.get('product_version'),
            [Parameter.from_dict(item)
             for item in data.get('family_parameters', [])],
            [FamilyType.from_dict(item) for item in data.get('types', [])])


def parse(xml_data):
    """Parse Part Atom XML into ``FamilyDetails``.

    Args:
        xml_data: The XML as bytes or text.

    Returns:
        A ``FamilyDetails``.

    Raises:
        ValueError: The data is not Part Atom XML.
    """
    root = _parse_root(xml_data)
    if root.tag != ATOM + 'entry':
        raise ValueError('Not Part Atom XML: root is {}'.format(root.tag))

    name = _text(root.find(ATOM + 'title'))
    category = ''
    for element in root.findall(ATOM + 'category'):
        if _text(element.find(ATOM + 'scheme')) == GROUPING_SCHEME:
            category = _text(element.find(ATOM + 'term'))
            break

    product_version = None
    version = root.find('{0}link/{1}design-file/{1}product-version'.format(
        ATOM, PART_ATOM))
    version_text = _text(version)
    if version_text.isdigit():
        product_version = int(version_text)

    family_parameters = []
    for group in root.findall('{0}features/{0}feature/{0}group'.format(
            PART_ATOM)):
        group_title = _text(group.find(PART_ATOM + 'title'))
        for element in group:
            if element.tag != PART_ATOM + 'title':
                family_parameters.append(_parameter(element, group_title))

    types = []
    for part in root.findall('{0}family/{0}part'.format(PART_ATOM)):
        type_name = _text(part.find(ATOM + 'title'))
        parameters = [_parameter(element) for element in part
                      if element.tag != ATOM + 'title']
        types.append(FamilyType(type_name, parameters))

    return FamilyDetails(name, category, product_version, family_parameters,
                         types)


def _parameter(element, group=''):
    tag = element.tag.split('}')[-1]
    name = element.get('displayName') or tag.replace('_', ' ')
    return Parameter(name, _text(element), group,
                     element.get('typeOfParameter', ''),
                     element.get('type', ''))


def _text(element):
    if element is None or element.text is None:
        return ''
    return element.text.strip()


def _parse_root(xml_data):
    try:
        return ElementTree.fromstring(xml_data)
    except ImportError:
        # COMPAT: an IronPython build without the expat parser. Build the
        # same element tree with System.Xml instead.
        return _parse_with_dotnet(xml_data)
    except ElementTree.ParseError as error:
        raise ValueError('Not Part Atom XML: {}'.format(error))


def _parse_with_dotnet(xml_data):  # pragma: no cover (IronPython only)
    from System.Xml import XmlDocument, XmlNodeType
    if not isinstance(xml_data, type(u'')):
        xml_data = xml_data.decode('utf-8')
    document = XmlDocument()
    document.LoadXml(xml_data.lstrip(u'\ufeff'))

    def convert(node):
        tag = '{{{}}}{}'.format(node.NamespaceURI, node.LocalName) \
            if node.NamespaceURI else node.LocalName
        element = ElementTree.Element(tag)
        for attribute in node.Attributes:
            if attribute.Prefix != 'xmlns' and attribute.Name != 'xmlns':
                element.set(attribute.LocalName, attribute.Value)
        text = []
        for child in node.ChildNodes:
            if child.NodeType == XmlNodeType.Element:
                element.append(convert(child))
            elif child.NodeType in (XmlNodeType.Text, XmlNodeType.CDATA):
                text.append(child.Value)
        element.text = u''.join(text) if text else None
        return element

    return convert(document.DocumentElement)
