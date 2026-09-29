# Allows reading EPUB file metadata without using external libraries
# using only the native zipfile and xml.etree.ElementTree modules
# We take advantage of the fact that an EPUB is actually a ZIP file.

import zipfile
from xml.etree import ElementTree as ET
from abc import ABC, abstractmethod


class Field(ABC):
    """Represents a normalized metadata field and how it should be rendered."""

    def __init__(self, name, value, file_as=None):
        self.name = name
        self.value = value
        self.file_as = file_as

    @property
    @abstractmethod
    def label(self):
        """Human-readable name used in the terminal output."""

    @abstractmethod
    def format_value(self):
        """Return the value as a string for printing."""

    def format_file_as(self):
        """Return the fallback file-as value for display."""
        if self.file_as is None:
            return None
        return f"{self.label} file-as"


class DublinCoreField(Field):
    """Concrete field formatter for Dublin Core metadata."""

    @property
    def label(self):
        return self.name.replace('_', ' ').title()

    def format_value(self):
        return str(self.value)


def get_epub_metadata(filepath):
    """
    Read EPUB file metadata without using external libraries
    taking advantage of the fact that an EPUB is actually a ZIP file.
    """
    with zipfile.ZipFile(filepath, 'r') as zip_file:
        # Read the container.xml file to find the path to the .opf file.
        container = ET.fromstring(zip_file.read('META-INF/container.xml'))
        # EPUBs use XML namespaces, we need to define them.
        ns_container = {'ns': 'urn:oasis:names:tc:opendocument:xmlns:container'}
        rootfile_tag = container.find('.//ns:rootfile', ns_container)
        if rootfile_tag is None:
            print("The content file was not found within the EPUB.")
            return
        
        opf_path = rootfile_tag.get('full-path')
        
        # Read the .opf file containing the metadata.
        opf = ET.fromstring(zip_file.read(opf_path))

    ns = {
        'opf': 'http://www.idpf.org/2007/opf',
        'dc':  'http://purl.org/dc/elements/1.1/',
    }

    metadata = opf.find('opf:metadata', ns) or opf.find('metadata')

    result = {}
    result['opf_path']    = opf_path
    result['epub_version'] = opf.get('version')

    # ─────────────────────────────────────────────
    # 1. DUBLIN CORE (dc:)
    # ─────────────────────────────────────────────
    dc_fields = [
        'title', 'creator', 'subject', 'description', 'publisher',
        'contributor', 'date', 'type', 'format', 'identifier',
        'source', 'language', 'relation', 'coverage', 'rights'
    ]

    result['dublin_core'] = {}
    for field in dc_fields:
        elements = metadata.findall(f'dc:{field}', ns)
        if elements:
            values = []
            for el in elements:
                entry = {'value': el.text}
                entry.update(el.attrib)
                values.append(entry)
            result['dublin_core'][field] = values

    # ─────────────────────────────────────────────
    # 2. OPF PACKAGE METADATA (<meta> not refines)
    # ─────────────────────────────────────────────
    result['opf_meta'] = {}
    for el in metadata.findall('opf:meta', ns) + metadata.findall('meta'):
        refines = el.get('refines')
        if refines:
            continue

        name     = el.get('name')
        property = el.get('property')
        content  = el.get('content') or el.text

        if property:
            result['opf_meta'][property] = content
        elif name:
            result['opf_meta'][name] = content

    # ─────────────────────────────────────────────
    # 3. META EXTENDED (refines="#id")
    # ─────────────────────────────────────────────
    result['meta_extended'] = {}
    for el in metadata.findall('opf:meta', ns) + metadata.findall('meta'):
        refines = el.get('refines')
        if not refines:
            continue

        ref_id   = refines.lstrip('#')
        property = el.get('property')
        value    = el.text

        if ref_id not in result['meta_extended']:
            result['meta_extended'][ref_id] = []
        result['meta_extended'][ref_id].append({
            'property': property,
            'value':    value,
            'scheme':   el.get('scheme')
        })

    # ─────────────────────────────────────────────
    # 4. ACCESIBILITY
    # ─────────────────────────────────────────────
    accessibility_properties = {
        'schema:accessMode',
        'schema:accessModeSufficient',
        'schema:accessibilityFeature',
        'schema:accessibilityHazard',
        'schema:accessibilitySummary',
        'schema:accessibilityAPI',
        'schema:accessibilityControl',
        'schema:certifiedBy',
        'schema:certifierCredential',
        'schema:certifierReport',
        'accessMode',
        'accessModeSufficient',
        'accessibilityFeature',
        'accessibilityHazard',
        'accessibilitySummary',
    }

    result['accessibility'] = {}
    for el in metadata.findall('opf:meta', ns) + metadata.findall('meta'):
        prop = el.get('property', '')
        if prop in accessibility_properties:
            if prop not in result['accessibility']:
                result['accessibility'][prop] = []
            result['accessibility'][prop].append(el.text)

    return result


def extract_epub_values(data):
    """
    Extracts the main value and the 'file-as' sorting attribute
    from an EPUB metadata dictionary.

    Args:
        datos (dict): The metadata dictionary extracted from the EPUB file.

    Returns:
        tuple: A tuple containing (main_value, file_as_value).
                Either can be None if not found.
    """
    # Get the main value ('value')
    main_value = data.get('value', None)
    
    # Look for the key ending in 'file-as', ignoring the URL namespace
    file_as = None
    for key, value in data.items():
        if key == 'file-as' or key.endswith('}file-as'):
            file_as = value
            break
            
    return main_value, file_as
