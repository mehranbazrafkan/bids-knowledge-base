#!/usr/bin/env python3
"""
Generate complete knowledge_base.jsonl and finetuning_dataset.jsonl
from original BIDS validation issue records.
"""

import json
import re
from collections import defaultdict

def load_original_records(filepath):
    """Load all validation issue records from original file."""
    records = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
                # Accept ValidationIssue type OR records with issue_code
                if record.get('knowledge_type') == 'ValidationIssue' or record.get('raw_content', {}).get('issue_code'):
                    records.append(record)
            except json.JSONDecodeError:
                continue
    return records

def extract_issue_info(record):
    """Extract structured information from a validation issue record."""
    raw = record.get('raw_content', {})
    rule_def = raw.get('rule_definition', {})
    issue = rule_def.get('issue', {})
    
    return {
        'issue_code': raw.get('issue_code'),
        'title': record.get('title', ''),
        'summary': record.get('summary', ''),
        'message': issue.get('message', ''),
        'severity': issue.get('level', 'warning'),
        'selectors': rule_def.get('selectors', []),
        'checks': rule_def.get('checks', []),
        'schema_rule': rule_def.get('issue', {}).get('code', ''),
        'bids_version': record.get('bids_version', '1.0.0+'),
        'schema_version': record.get('schema_version', '1.0.0+'),
        'modality': infer_modality(record),
        'legacy_number': raw.get('legacy_issue_number'),
        'source_file': record.get('source', {}).get('file', ''),
        'line_start': record.get('source', {}).get('line_start'),
        'line_end': record.get('source', {}).get('line_end'),
        'related_suffixes': raw.get('related_suffixes', []),
        'related_metadata': raw.get('related_metadata_fields', []),
        'retrieval_text': record.get('retrieval_text', '')
    }

def infer_modality(record):
    """Infer modality from validation issue record."""
    source_file = record.get('source', {}).get('file', '') or ''
    retrieval_text = (record.get('retrieval_text', '') or '').lower()
    
    modality_map = {
        'asl': 'asl',
        'dwi': 'dwi',
        'fmap': 'fmap',
        'anat': 'anat',
        'func': 'func',
        'meg': 'meg',
        'eeg': 'eeg',
        'ieeg': 'ieeg',
        'pet': 'pet',
        'nirs': 'nirs',
        'mrs': 'mrs',
        'beh': 'beh',
        'dataset': 'all',
        'privacy': 'all',
        'channels': 'all',
        'events': 'all',
        'references': 'all',
        'atlas': 'derivatives'
    }
    
    for key, modality in modality_map.items():
        if key in source_file or key in retrieval_text:
            return modality
    
    return 'all'

def generate_retrieval_text(issue):
    """Generate optimized retrieval text for RAG."""
    severity = issue['severity']
    code = issue['issue_code']
    modality = issue['modality']
    schema_rule = issue.get('schema_rule', '')
    legacy = f" Legacy {issue['legacy_number']}" if issue.get('legacy_number') else ''
    
    # Get first selector for context
    selectors = issue.get('selectors', [])
    selector_hint = selectors[0] if selectors else ''
    
    return f"{code} {severity}: {issue['summary']}. {modality} data.{legacy}. Schema: {schema_rule}"

def create_knowledge_base_entry(issue, entry_type):
    """Create a knowledge base entry for a specific type."""
    code = issue['issue_code']
    severity = issue['severity']
    
    base = {
        'knowledge_type': entry_type,
        'issue_code': code,
        'bids_version': issue['bids_version'],
        'schema_version': issue['schema_version'],
        'modality': issue['modality'],
        'source': {
            'repository': 'https://github.com/bids-standard/bids-specification',
            'file': issue.get('source_file', ''),
            'lines': f"{issue.get('line_start', '?')}-{issue.get('line_end', '?')}"
        }
    }
    
    if entry_type == 'Error':
        base['id'] = f"kb_error_{code}"
        base['title'] = f"{code}"
        base['summary'] = issue['summary']
        base['problem_definition'] = issue['message'].strip()
        base['severity'] = 'error'
        base['selectors'] = issue.get('selectors', [])
        base['assertions'] = issue.get('checks', [])
        base['schema_rule'] = issue.get('schema_rule', '')
        if issue.get('legacy_number'):
            base['legacy_issue_number'] = issue['legacy_number']
        base['retrieval_text'] = generate_retrieval_text(issue)
        
    elif entry_type == 'Warning':
        base['id'] = f"kb_warning_{code}"
        base['title'] = f"{code}"
        base['summary'] = issue['summary']
        base['problem_definition'] = issue['message'].strip()
        base['severity'] = 'warning'
        base['selectors'] = issue.get('selectors', [])
        base['assertions'] = issue.get('checks', [])
        base['schema_rule'] = issue.get('schema_rule', '')
        if issue.get('legacy_number'):
            base['legacy_issue_number'] = issue['legacy_number']
        base['retrieval_text'] = generate_retrieval_text(issue)
        
    elif entry_type == 'ErrorCause':
        base['id'] = f"kb_error_{code}_cause"
        base['title'] = f"Why {code} occurs"
        base['summary'] = f"Common causes for {code} validation error"
        base['causes'] = generate_causes(issue, 'error')
        base['retrieval_text'] = f"{code} causes: " + ", ".join([c['cause'] for c in base['causes']])
        
    elif entry_type == 'WarningCause':
        base['id'] = f"kb_warning_{code}_cause"
        base['title'] = f"Why {code} occurs"
        base['summary'] = f"Common causes for {code} validation warning"
        base['causes'] = generate_causes(issue, 'warning')
        base['retrieval_text'] = f"{code} causes: " + ", ".join([c['cause'] for c in base['causes']])
        
    elif entry_type == 'ErrorResolution':
        base['id'] = f"kb_error_{code}_fix"
        base['title'] = f"How to fix {code}"
        base['summary'] = f"Steps to resolve {code} error"
        base['resolution_steps'] = generate_resolution_steps(issue, 'error')
        base['example'] = generate_example(issue)
        base['retrieval_text'] = f"Fix {code}: " + ", ".join([s['action'] for s in base['resolution_steps'][:3]])
        
    elif entry_type == 'WarningResolution':
        base['id'] = f"kb_warning_{code}_fix"
        base['title'] = f"How to fix {code}"
        base['summary'] = f"Steps to resolve {code} warning"
        base['resolution_steps'] = generate_resolution_steps(issue, 'warning')
        base['example'] = generate_example(issue)
        base['retrieval_text'] = f"Fix {code}: " + ", ".join([s['action'] for s in base['resolution_steps'][:3]])
    
    return base

def generate_causes(issue, severity):
    """Generate common causes for a validation issue."""
    code = issue.get('issue_code') or ''
    source_file = issue.get('source_file') or ''
    message = issue.get('message') or ''
    code_lower = code.lower() if code else ''
    message_lower = message.lower() if message else ''
    
    # Generic cause templates based on issue patterns
    causes = []
    
    checks_str = str(issue.get('checks', []))
    if 'count' in checks_str or 'match' in checks_str:
        causes.extend([
            {'cause': 'File editing mismatch', 'description': f'{code} often occurs when files are edited independently without maintaining consistency'},
            {'cause': 'Pipeline processing error', 'description': 'Automated processing pipeline created mismatched metadata'},
            {'cause': 'Manual metadata entry error', 'description': 'Sidecar metadata manually entered with incorrect values'}
        ])
    
    if 'missing' in code_lower or 'not found' in message_lower:
        causes.extend([
            {'cause': 'File not copied', 'description': 'Required file not transferred with dataset'},
            {'cause': 'Naming mismatch', 'description': 'Filename doesn\'t match BIDS naming convention'},
            {'cause': 'Incomplete data transfer', 'description': 'Dataset transfer interrupted or incomplete'}
        ])
    
    if 'dimension' in code_lower or 'volume' in code_lower:
        causes.extend([
            {'cause': 'NIfTI processing error', 'description': 'NIfTI file modified without updating associated files'},
            {'cause': 'Temporal cropping', 'description': '4D NIfTI cropped without updating metadata'},
            {'cause': 'Conversion artifact', 'description': 'DICOM to NIfTI conversion introduced dimension mismatch'}
        ])
    
    if 'privacy' in source_file or 'AGE' in code:
        causes.extend([
            {'cause': 'Raw data imported', 'description': 'Source data imported without de-identification'},
            {'cause': 'Legacy dataset', 'description': 'Dataset created before privacy requirements'},
            {'cause': 'Calculation error', 'description': 'Age or date calculated without privacy checks'}
        ])
    
    # Default causes if none matched
    if not causes:
        causes = [
            {'cause': 'Metadata inconsistency', 'description': f'Metadata fields inconsistent with data files'},
            {'cause': 'Manual editing error', 'description': 'Manual file editing introduced inconsistency'},
            {'cause': 'Pipeline bug', 'description': 'Automated pipeline generated incorrect values'}
        ]
    
    return causes[:3]  # Limit to 3 causes

def generate_resolution_steps(issue, severity):
    """Generate resolution steps for a validation issue."""
    code = issue.get('issue_code') or ''
    code_lower = code.lower() if code else ''
    
    steps = []
    
    # Generic resolution template
    if 'count' in str(issue.get('checks', [])) or 'match' in str(issue.get('checks', [])):
        steps = [
            {'step': 1, 'action': 'Identify mismatch', 'description': f'Compare metadata values with actual data file properties'},
            {'step': 2, 'action': 'Update metadata', 'description': 'Correct sidecar JSON or TSV file to match'},
            {'step': 3, 'action': 'Re-validate', 'description': 'Run BIDS validator to confirm resolution'}
        ]
    
    if 'missing' in code_lower:
        steps = [
            {'step': 1, 'action': 'Locate missing file', 'description': 'Find the required file in your data'},
            {'step': 2, 'action': 'Rename correctly', 'description': 'Ensure filename follows BIDS convention'},
            {'step': 3, 'action': 'Place in correct location', 'description': 'Move file to proper BIDS directory structure'},
            {'step': 4, 'action': 'Re-validate', 'description': 'Run BIDS validator to confirm resolution'}
        ]
    
    if 'dimension' in code_lower or 'volume' in code_lower:
        steps = [
            {'step': 1, 'action': 'Check NIfTI header', 'description': 'Use fslinfo or similar to inspect dimensions'},
            {'step': 2, 'action': 'Verify associated files', 'description': 'Check bval/bvec/TSV files match NIfTI'},
            {'step': 3, 'action': 'Regenerate or align', 'description': 'Regenerate mismatched files or update metadata'},
            {'step': 4, 'action': 'Re-validate', 'description': 'Run BIDS validator to confirm resolution'}
        ]
    
    source_file = issue.get('source_file') or ''
    if 'privacy' in source_file or 'AGE' in code:
        steps = [
            {'step': 1, 'action': 'Identify affected data', 'description': 'Find all privacy violations in dataset'},
            {'step': 2, 'action': 'Apply de-identification', 'description': 'Replace identifiable values with compliant alternatives'},
            {'step': 3, 'action': 'Document changes', 'description': 'Record de-identification in CHANGES file'},
            {'step': 4, 'action': 'Re-validate', 'description': 'Run BIDS validator to confirm resolution'}
        ]
    
    # Default steps if none matched
    if not steps:
        steps = [
            {'step': 1, 'action': 'Review specification', 'description': 'Check BIDS specification for requirement'},
            {'step': 2, 'action': 'Correct the issue', 'description': 'Update files to comply with specification'},
            {'step': 3, 'action': 'Re-validate', 'description': 'Run BIDS validator to confirm resolution'}
        ]
    
    return steps

def generate_example(issue):
    """Generate example for a validation issue."""
    code = issue['issue_code']
    
    examples = {
        'ACCEL_CHANNEL_COUNT': {
            'channels_tsv': 'name\ttype\nNIRS01\tNIRS\nACCEL01\tACCEL\nACCEL02\tACCEL',
            'correct_sidecar': {'ACCELChannelCount': 2},
            'incorrect_sidecar': {'ACCELChannelCount': 3}
        },
        'AGE_89': {
            'before': {'participant_id': ['sub-001', 'sub-002'], 'age': [25, 92]},
            'after': {'participant_id': ['sub-001', 'sub-002'], 'age': [25, '89+']}
        },
        'BVAL_MULTIPLE_ROWS': {
            'incorrect': '0 1000\n0 1000',
            'correct': '0 1000 0 1000'
        },
        'BVEC_NUMBER_ROWS': {
            'correct': '0 1 0 0\n1 0 0 0\n0 0 1 1'
        },
        'ASLCONTEXT_TSV_NOT_CONSISTENT': {
            'nifti_info': 'dim[4] = 120 volumes',
            'tsv_should_have': '120 data rows plus header',
            'common_cause': 'Temporal cropping of NIfTI without updating aslcontext.tsv'
        }
    }
    
    return examples.get(code, {
        'note': f'See BIDS specification for {code} requirements',
        'schema_rule': issue.get('schema_rule', '')
    })

def create_finetuning_entry(issue, prompt_type='what'):
    """Create a finetuning dataset entry with 4-part response structure."""
    code = issue['issue_code']
    severity = issue['severity']
    modality = issue['modality']
    legacy = f" Legacy {issue['legacy_number']}" if issue.get('legacy_number') else ''
    schema = issue.get('schema_rule', '')
    
    causes = generate_causes(issue, severity)
    steps = generate_resolution_steps(issue, severity)
    example = generate_example(issue)
    
    # Generate prompts based on type
    prompts = []
    
    if prompt_type == 'what':
        prompts.append(f"What is {code}?")
        prompts.append(f"Explain {code} validation issue")
        prompts.append(f"What does {code} mean?")
    elif prompt_type == 'how':
        prompts.append(f"How do I fix {code}?")
        prompts.append(f"How to resolve {code} error?")
        prompts.append(f"Fix for {code}")
    
    # Build completion with 4-part structure
    completion_parts = []
    
    # What is the problem
    if severity == 'error':
        completion_parts.append(f"**What is the problem:**\n{code} is an error where {issue['summary'].lower()}.")
    else:
        completion_parts.append(f"**What is the problem:**\n{code} is a warning indicating {issue['summary'].lower()}.")
    
    # Why it happened
    completion_parts.append("\n**Why it happened:**")
    for cause in causes:
        completion_parts.append(f"- {cause['cause']}")
    
    # How to fix that
    completion_parts.append("\n**How to fix that:**")
    for i, step in enumerate(steps, 1):
        completion_parts.append(f"{i}. {step['action']}")
    
    # Example
    completion_parts.append("\n**Example:**")
    if 'before' in example and 'after' in example:
        completion_parts.append(f"Before: {json.dumps(example['before'])}")
        completion_parts.append(f"After: {json.dumps(example['after'])}")
    elif 'correct' in example:
        completion_parts.append(f"Correct: {example['correct']}")
    elif 'incorrect' in example:
        completion_parts.append(f"Incorrect: {example.get('incorrect', 'N/A')}")
        completion_parts.append(f"Correct: {example.get('correct', 'N/A')}")
    else:
        completion_parts.append(f"See BIDS specification: {schema}")
    
    # Footer with metadata
    footer = f"\n\nBIDS {issue['bids_version']} | {modality} | {severity.title()}"
    if legacy:
        footer += f" |{legacy}"
    if schema:
        footer += f"\nSchema: {schema}"
    
    completion_parts.append(footer)
    
    completion = "\n".join(completion_parts)
    
    # Generate entries for each prompt
    entries = []
    for prompt in prompts:
        entries.append({
            'prompt': prompt,
            'completion': completion
        })
    
    return entries

def main():
    # Load original records - use raw_records.jsonl for full validation issue details
    print("Loading original validation issue records...")
    records = load_original_records('artifacts/raw_records.jsonl')
    print(f"Found {len(records)} validation issue records")
    
    # Group by issue code
    issues_by_code = defaultdict(list)
    for record in records:
        info = extract_issue_info(record)
        issues_by_code[info['issue_code']].append(info)
    
    print(f"Found {len(issues_by_code)} unique issue codes")
    
    # Generate knowledge base entries
    knowledge_base = []
    
    # Add concept entries first
    knowledge_base.append({
        'id': 'kb_concept_bids_versions',
        'knowledge_type': 'Concept',
        'title': 'BIDS Specification Versions',
        'summary': 'Key BIDS specification versions and major changes',
        'version_history': [
            {'version': '1.0.0', 'released': '2016', 'major_changes': ['Initial BIDS release', 'Core MRI/EEG/MEG/iEEG support']},
            {'version': '1.1.0', 'released': '2017', 'major_changes': ['PET modality', 'ASL perfusion']},
            {'version': '1.2.0', 'released': '2018', 'major_changes': ['iEEG improvements', 'NIRS initial support']},
            {'version': '1.3.0', 'released': '2019', 'major_changes': ['MRS spectroscopy', 'Microscopy']},
            {'version': '1.4.0', 'released': '2019', 'major_changes': ['EEG improvements', 'Behavioral data']},
            {'version': '1.5.0', 'released': '2020', 'major_changes': ['Genetic information', 'Sample entity']},
            {'version': '1.6.0', 'released': '2021', 'major_changes': ['NIRS full support', 'Motion data']},
            {'version': '1.7.0', 'released': '2022', 'major_changes': ['Derivatives specification', 'Common derivatives']},
            {'version': '1.8.0', 'released': '2022', 'major_changes': ['MEG improvements', 'Coordinate systems']},
            {'version': '1.9.0', 'released': '2023-06', 'major_changes': ['Privacy checks (AGE_89)', 'MEG metadata requirements']},
            {'version': '1.10.0', 'released': '2024-01', 'major_changes': ['ASL context validation', 'NIRS channel validation', 'Age units (AGE_UNITS)']},
            {'version': '1.11.0', 'released': '2024-06', 'major_changes': ['BIDS URI support', 'Enhanced file references', 'MEG empty-room validation']},
            {'version': '1.11.3-dev', 'released': 'development', 'major_changes': ['Schema 2.1.0-dev', 'Ongoing refinements']}
        ],
        'schema_versions': [
            {'version': '1.0.0', 'compatible_bids': '1.9.0+'},
            {'version': '2.0.0', 'compatible_bids': '1.10.0+'},
            {'version': '2.1.0-dev', 'compatible_bids': '1.11.3-dev'}
        ],
        'retrieval_text': 'BIDS versions: 1.0.0 (initial), 1.9.0 (privacy), 1.10.0 (ASL/NIRS), 1.11.0 (BIDS URIs), 1.11.3-dev (current). Schema: 1.0.0, 2.0.0, 2.1.0-dev'
    })
    
    knowledge_base.append({
        'id': 'kb_concept_validation_severity',
        'knowledge_type': 'Concept',
        'title': 'BIDS Validation Severity Levels',
        'summary': 'Understanding BIDS validation severity levels',
        'severity_levels': [
            {'level': 'error', 'description': 'Must fix for BIDS compliance', 'examples': ['ACCEL_CHANNEL_COUNT', 'ASLCONTEXT_TSV_NOT_CONSISTENT', 'DWI_MISSING_BVAL']},
            {'level': 'warning', 'description': 'Should fix, dataset may still be valid', 'examples': ['AGE_89', 'AGE_UNITS', 'EVENTS_TSV_MISSING']},
            {'level': 'recommended', 'description': 'Best practice suggestions', 'examples': ['B0_FIELD_SOURCE_RECOMMENDED', 'ATLAS_DESCRIPTION_RECOMMENDED']}
        ],
        'priority_order': ['1. Fix all errors first', '2. Address warnings (especially privacy)', '3. Consider recommendations'],
        'retrieval_text': 'BIDS severity: error (must fix), warning (should fix), recommended (best practice). Priority: errors > warnings > recommendations'
    })
    
    knowledge_base.append({
        'id': 'kb_concept_bids_uri',
        'knowledge_type': 'Concept',
        'title': 'BIDS URI Format',
        'summary': 'BIDS URI syntax for cross-dataset file references',
        'format': 'bids:<entity-value>/<entity-value>/.../file.ext',
        'examples': [
            {'use': 'Empty-room reference', 'example': 'bids:sub-emptyroom/ses-20230101/meg/sub-emptyroom_ses-20230101_task-noise_meg.fif'},
            {'use': 'Template reference', 'example': 'bids:template/MNI152NLin2009cAsym_T1w.nii.gz'},
            {'use': 'Cross-subject reference', 'example': 'bids:sub-02/ses-pre/anat/sub-02_ses-pre_T1w.nii.gz'}
        ],
        'introduced_version': '1.11.0',
        'retrieval_text': 'BIDS URI format: bids:<path>/file.ext. Introduced 1.11.0. Enables cross-dataset references for AssociatedEmptyRoom, IntendedFor, etc.'
    })
    
    # Process each unique issue code
    processed_codes = set()
    for record in records:
        info = extract_issue_info(record)
        code = info['issue_code']
        
        if code in processed_codes:
            continue
        
        processed_codes.add(code)
        severity = info['severity']
        
        # Create main error/warning entry
        entry_type = 'Error' if severity == 'error' else 'Warning'
        kb_entry = create_knowledge_base_entry(info, entry_type)
        knowledge_base.append(kb_entry)
        
        # Create cause entry
        cause_type = 'ErrorCause' if severity == 'error' else 'WarningCause'
        cause_entry = create_knowledge_base_entry(info, cause_type)
        knowledge_base.append(cause_entry)
        
        # Create resolution entry
        fix_type = 'ErrorResolution' if severity == 'error' else 'WarningResolution'
        fix_entry = create_knowledge_base_entry(info, fix_type)
        knowledge_base.append(fix_entry)
    
    print(f"Generated {len(knowledge_base)} knowledge base entries")
    
    # Write knowledge base
    with open('knowledge_base.jsonl', 'w', encoding='utf-8') as f:
        for entry in knowledge_base:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    # Generate finetuning dataset
    finetuning_entries = []
    processed_codes = set()
    
    for record in records:
        info = extract_issue_info(record)
        code = info['issue_code']
        
        if code in processed_codes:
            continue
        
        processed_codes.add(code)
        
        # Generate what/how entries
        what_entries = create_finetuning_entry(info, 'what')
        how_entries = create_finetuning_entry(info, 'how')
        finetuning_entries.extend(what_entries)
        finetuning_entries.extend(how_entries)
    
    # Add general Q&A entries
    general_qa = [
        {
            'prompt': 'What are BIDS validation severity levels?',
            'completion': '**What is the problem:**\nBIDS validator reports issues at different severity levels.\n\n**Why it happened:**\nDifferent violations have different impact on compliance.\n\n**How to fix that:**\n1. Fix all errors first (required for compliance)\n2. Address warnings (especially privacy)\n3. Consider recommendations\n\n**Example:**\n- Error: DWI_MISSING_BVAL (must fix)\n- Warning: AGE_89 (should fix)\n- Recommended: B0_FIELD_SOURCE_RECOMMENDED\n\nPriority: errors > warnings > recommendations'
        },
        {
            'prompt': 'What changed in BIDS 1.11.0?',
            'completion': '**Key changes in BIDS 1.11.0:**\n\n1. **BIDS URI Support**\n   - File refs use `bids:` prefix\n   - Cross-dataset references enabled\n   - Affects: AssociatedEmptyRoom, IntendedFor\n\n2. **Enhanced MEG**\n   - Stricter empty-room validation\n   - Better cross-modal references\n\n3. **Schema Updates**\n   - Schema 2.0.0+ compatibility\n   - Improved validation context\n\n**Example BIDS URI:**\n`bids:sub-01/ses-pre/anat/sub-01_ses-pre_T1w.nii.gz`\n\nPrevious: 1.10.0 | Schema: 2.0.0+ | Released: 2024-06'
        },
        {
            'prompt': 'What validation errors exist for ASL?',
            'completion': '**ASL Validation Errors:**\n\n1. **ASLCONTEXT_TSV_NOT_CONSISTENT** (error)\n   - TSV rows ≠ NIfTI volumes\n   - Fix: Align with dim[4]\n\n2. **FLIP_ANGLE_NOT_MATCHING_NIFTI** (error)\n   - FlipAngle array length ≠ volumes\n   - Fix: Match array to dim[4]\n\n3. **LABELING_DURATION_NOT_MATCHING_ASLCONTEXT_TSV** (error)\n   - LabelingDuration count ≠ TSV rows\n   - Fix: Match count to TSV\n\n4. **M0Type_SET_INCORRECTLY** (error)\n   - M0Type inconsistent with files\n   - Fix: Align M0Type with m0scan presence\n\nBIDS 1.10.0+ | ASL'
        }
    ]
    finetuning_entries.extend(general_qa)
    
    print(f"Generated {len(finetuning_entries)} finetuning entries")
    
    # Write finetuning dataset
    with open('finetuning_dataset.jsonl', 'w', encoding='utf-8') as f:
        for entry in finetuning_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    print("\nDone! Files created:")
    print("- knowledge_base.jsonl")
    print("- finetuning_dataset.jsonl")

if __name__ == '__main__':
    main()
