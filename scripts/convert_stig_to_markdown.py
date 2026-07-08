"""
STIG XML to Markdown Converter

Converts STIG XCCDF XML files to Markdown format for Genesis RAG upload.
Genesis RAG accepts markdown but not XML, so we convert the STIG documentation
to a format suitable for vector database ingestion.

Usage:
    python scripts/convert_stig_to_markdown.py --xml <path_to_xml> --output <output_md_path>

Example:
    python scripts/convert_stig_to_markdown.py \
        --xml "C:\path\to\U_RHEL_8_V2R7_Manual-xccdf.xml" \
        --output "data/input/RHEL_8_STIG_V2R7.md"
"""

import xml.etree.ElementTree as ET
import argparse
import os
import sys
from pathlib import Path


def convert_stig_xml_to_markdown(xml_path: str, output_path: str) -> None:
    """
    Convert STIG XCCDF XML to Markdown for Genesis RAG upload.
    
    Args:
        xml_path: Path to STIG XML file
        output_path: Path for output Markdown file
        
    Raises:
        FileNotFoundError: If XML file doesn't exist
        ET.ParseError: If XML is malformed
    """
    
    # Validate input file exists
    if not os.path.exists(xml_path):
        raise FileNotFoundError(f"STIG XML file not found: {xml_path}")
    
    print(f"[1/4] Reading STIG XML: {xml_path}")
    
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except ET.ParseError as e:
        raise ET.ParseError(f"Failed to parse STIG XML: {e}")
    
    # XCCDF namespace handling
    # STIG files use NIST XCCDF 1.1 or 1.2 namespace
    ns = {
        'xccdf': 'http://checklists.nist.gov/xccdf/1.1',
        'xccdf-1.2': 'http://checklists.nist.gov/xccdf/1.2',
        'dc': 'http://purl.org/dc/elements/1.1/'
    }
    
    print("[2/4] Extracting STIG metadata and rules...")
    
    # Start building markdown content
    markdown_lines = []
    
    # Extract STIG metadata from Benchmark element
    benchmark = root.find('.//xccdf:Benchmark', ns) or root.find('.//xccdf-1.2:Benchmark', ns) or root
    
    title = benchmark.find('.//xccdf:title', ns) or benchmark.find('.//xccdf-1.2:title', ns)
    description = benchmark.find('.//xccdf:description', ns) or benchmark.find('.//xccdf-1.2:description', ns)
    version = benchmark.find('.//xccdf:version', ns) or benchmark.find('.//xccdf-1.2:version', ns)
    release_info = benchmark.find('.//xccdf:plain-text[@id="release-info"]', ns) or \
                   benchmark.find('.//xccdf-1.2:plain-text[@id="release-info"]', ns)
    
    # Write header
    markdown_lines.append("# STIG Documentation - Converted for Genesis RAG\n\n")
    
    if title is not None:
        markdown_lines.append(f"# {title.text}\n\n")
    
    if version is not None:
        markdown_lines.append(f"**Version:** {version.text}\n")
    
    if release_info is not None:
        markdown_lines.append(f"**Release Info:** {release_info.text}\n")
    
    if description is not None:
        desc_text = description.text or ""
        # Clean up description text
        desc_text = " ".join(desc_text.split())  # Normalize whitespace
        markdown_lines.append(f"\n**Description:** {desc_text}\n")
    
    markdown_lines.append("\n---\n\n")
    markdown_lines.append("# STIG Rules and Requirements\n\n")
    markdown_lines.append("This document contains all STIG rules with Check Text for validation.\n\n")
    markdown_lines.append("---\n\n")
    
    # Extract all Groups (each Group contains a Rule)
    groups = root.findall('.//xccdf:Group', ns) or root.findall('.//xccdf-1.2:Group', ns)
    
    rule_count = 0
    for group in groups:
        rule = group.find('.//xccdf:Rule', ns) or group.find('.//xccdf-1.2:Rule', ns)
        if rule is None:
            continue
        
        rule_count += 1
        
        # Extract rule metadata
        rule_id = rule.get('id', 'Unknown')
        vuln_id = group.get('id', 'Unknown')
        severity = rule.get('severity', 'medium')
        
        # Extract rule elements
        rule_title = rule.find('xccdf:title', ns) or rule.find('xccdf-1.2:title', ns)
        rule_description = rule.find('xccdf:description', ns) or rule.find('xccdf-1.2:description', ns)
        
        # Check content is crucial for Gap Coverage and Determination agents
        check = rule.find('.//xccdf:check', ns) or rule.find('.//xccdf-1.2:check', ns)
        check_content = None
        if check is not None:
            check_content = check.find('.//xccdf:check-content', ns) or \
                           check.find('.//xccdf-1.2:check-content', ns)
        
        # Fix text for remediation
        fixtext = rule.find('.//xccdf:fixtext', ns) or rule.find('.//xccdf-1.2:fixtext', ns)
        
        # Format as Markdown with clear section headers
        markdown_lines.append(f"## {vuln_id}\n\n")
        markdown_lines.append(f"**Rule ID:** {rule_id}\n\n")
        markdown_lines.append(f"**Severity:** {severity.upper()}\n\n")
        
        if rule_title is not None:
            title_text = rule_title.text or ""
            markdown_lines.append(f"**Title:** {title_text}\n\n")
        
        if rule_description is not None:
            desc_text = rule_description.text or ""
            # Clean up description - often has XML tags embedded
            desc_text = desc_text.replace("<VulnDiscussion>", "**Vulnerability Discussion:**\n")
            desc_text = desc_text.replace("</VulnDiscussion>", "\n")
            desc_text = desc_text.replace("<FalsePositives>", "**False Positives:**\n")
            desc_text = desc_text.replace("</FalsePositives>", "\n")
            desc_text = desc_text.replace("<FalseNegatives>", "**False Negatives:**\n")
            desc_text = desc_text.replace("</FalseNegatives>", "\n")
            desc_text = desc_text.replace("<Documentable>", "**Documentable:**\n")
            desc_text = desc_text.replace("</Documentable>", "\n")
            desc_text = desc_text.replace("<Mitigations>", "**Mitigations:**\n")
            desc_text = desc_text.replace("</Mitigations>", "\n")
            
            markdown_lines.append(f"**Description:**\n{desc_text}\n\n")
        
        # CRITICAL: Check Text is what agents query for validation commands
        if check_content is not None:
            check_text = check_content.text or ""
            markdown_lines.append(f"**Check Text:**\n```\n{check_text.strip()}\n```\n\n")
        else:
            markdown_lines.append(f"**Check Text:** Not specified\n\n")
        
        if fixtext is not None:
            fix_text = fixtext.text or ""
            markdown_lines.append(f"**Fix Text:**\n```\n{fix_text.strip()}\n```\n\n")
        
        markdown_lines.append("\n---\n\n")
    
    print(f"[3/4] Extracted {rule_count} STIG rules")
    
    # Write to output file
    print(f"[4/4] Writing Markdown to: {output_path}")
    
    # Ensure output directory exists
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(markdown_lines)
    
    print(f"\n✅ SUCCESS: Converted {rule_count} STIG rules to Markdown")
    print(f"📄 Output file: {output_path}")
    print(f"📊 File size: {os.path.getsize(output_path) / 1024:.2f} KB")
    print(f"\n📤 Next step: Upload {os.path.basename(output_path)} to Genesis agents:")
    print(f"   - Gap Coverage Agent (RAG Tool Mode)")
    print(f"   - Determination Agent (RAG Tool Mode)")


def main():
    parser = argparse.ArgumentParser(
        description="Convert STIG XCCDF XML to Markdown for Genesis RAG upload",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/convert_stig_to_markdown.py \\
    --xml "C:\\path\\to\\U_RHEL_8_V2R7_Manual-xccdf.xml" \\
    --output "data/input/RHEL_8_STIG_V2R7.md"
  
  python scripts/convert_stig_to_markdown.py \\
    --xml "/mnt/c/stig/U_RHEL_8_V2R7_Manual-xccdf.xml" \\
    --output "data/input/RHEL_8_STIG_V2R7.md"
        """
    )
    
    parser.add_argument(
        "--xml",
        required=True,
        help="Path to STIG XCCDF XML file"
    )
    
    parser.add_argument(
        "--output",
        required=True,
        help="Path for output Markdown file"
    )
    
    args = parser.parse_args()
    
    try:
        convert_stig_xml_to_markdown(args.xml, args.output)
    except Exception as e:
        print(f"\n❌ ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
