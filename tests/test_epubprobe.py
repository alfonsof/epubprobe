import io
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

from epub_metadata_parser import DublinCoreField, extract_epub_values, get_epub_metadata
from epubprobe import get_epub_info


class TestDublinCoreField(unittest.TestCase):
    def test_label_and_value_formatting(self):
        field = DublinCoreField('creator', 'Jane Doe')

        self.assertEqual(field.label, 'Creator')
        self.assertEqual(field.format_value(), 'Jane Doe')

    def test_format_file_as_when_present(self):
        field = DublinCoreField('creator', 'Jane Doe', 'Doe, Jane')

        self.assertEqual(field.format_file_as(), 'Creator file-as')


class TestExtractEpubValues(unittest.TestCase):
    def test_extracts_primary_value_and_file_as(self):
        data = {'value': 'John Doe', 'file-as': 'Doe, John'}

        self.assertEqual(extract_epub_values(data), ('John Doe', 'Doe, John'))

    def test_extracts_namespaced_file_as_attribute(self):
        data = {'value': 'John Doe', '{http://www.idpf.org/2007/opf}file-as': 'Doe, John'}

        self.assertEqual(extract_epub_values(data), ('John Doe', 'Doe, John'))


class TestGetEpubMetadata(unittest.TestCase):
    def _build_epub(self, file_name='sample.epub'):
        temp_dir = tempfile.TemporaryDirectory()
        epub_path = Path(temp_dir.name) / file_name

        container_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
'''

        opf_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<package version="3.0" xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>Sample Title</dc:title>
    <dc:creator file-as="Doe, John">John Doe</dc:creator>
    <dc:language>es</dc:language>
    <meta property="belongs-to-collection">Classic</meta>
    <meta refines="#creator" property="role">aut</meta>
    <meta property="schema:accessibilityFeature">readingOrder</meta>
  </metadata>
</package>
'''

        with zipfile.ZipFile(epub_path, 'w') as epub:
            epub.writestr('META-INF/container.xml', container_xml)
            epub.writestr('OEBPS/content.opf', opf_xml)

        return temp_dir, epub_path

    def test_get_epub_metadata_parses_core_metadata(self):
        temp_dir, epub_path = self._build_epub()
        try:
            metadata = get_epub_metadata(str(epub_path))

            self.assertEqual(metadata['opf_path'], 'OEBPS/content.opf')
            self.assertEqual(metadata['epub_version'], '3.0')
            self.assertIn('title', metadata['dublin_core'])
            self.assertEqual(metadata['dublin_core']['title'][0]['value'], 'Sample Title')
            self.assertEqual(metadata['dublin_core']['creator'][0]['file-as'], 'Doe, John')
            self.assertEqual(metadata['dublin_core']['language'][0]['value'], 'es')
        finally:
            temp_dir.cleanup()

    def test_get_epub_metadata_parses_opf_meta_and_accessibility(self):
        temp_dir, epub_path = self._build_epub()
        try:
            metadata = get_epub_metadata(str(epub_path))

            self.assertEqual(metadata['opf_meta']['belongs-to-collection'], 'Classic')
            self.assertEqual(metadata['meta_extended']['creator'][0]['property'], 'role')
            self.assertEqual(metadata['meta_extended']['creator'][0]['value'], 'aut')
            self.assertEqual(metadata['accessibility']['schema:accessibilityFeature'], ['readingOrder'])
        finally:
            temp_dir.cleanup()


class TestEpubCliOutput(unittest.TestCase):
    def test_get_epub_info_prints_metadata_summary(self):
        temp_dir = tempfile.TemporaryDirectory()
        try:
            epub_path = Path(temp_dir.name) / 'sample.epub'
            container_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
'''
            opf_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<package version="3.0" xmlns="http://www.idpf.org/2007/opf">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>Sample Title</dc:title>
    <dc:creator>John Doe</dc:creator>
    <dc:language>es</dc:language>
    <meta property="schema:accessibilityFeature">readingOrder</meta>
  </metadata>
</package>
'''

            with zipfile.ZipFile(epub_path, 'w') as epub:
                epub.writestr('META-INF/container.xml', container_xml)
                epub.writestr('OEBPS/content.opf', opf_xml)

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                get_epub_info(str(epub_path))

            output = buffer.getvalue()
            self.assertIn('ANALYZING FILE: sample.epub', output)
            self.assertIn('EPUB METADATA', output)
            self.assertIn('Sample Title', output)
            self.assertIn('John Doe', output)
            self.assertIn('readingOrder', output)
        finally:
            temp_dir.cleanup()


if __name__ == '__main__':
    unittest.main()
