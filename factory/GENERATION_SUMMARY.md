# Complete BIDS Knowledge Base Generation Summary

## Generated Files

### 1. `knowledge_base.jsonl` (108 entries, 101 KB)
Complete atomic knowledge base with all BIDS validation issues decomposed into:
- **3 Concept entries**: BIDS versions, validation severity levels, BIDS URI format
- **35 Error/Warning entries**: One for each unique validation issue code
- **35 Cause entries**: Common causes for each validation issue
- **35 Resolution entries**: Step-by-step fixes with examples

### 2. `finetuning_dataset.jsonl` (213 entries, 128 KB)
Complete Q&A dataset with 4-part response structure:
- **What is the problem**: Clear problem definition
- **Why it happened**: Common causes
- **How to fix that**: Step-by-step resolution
- **Example**: Concrete examples with before/after

## Coverage: All 35 BIDS Validation Issues

### Anat (Structural Imaging)
1. `PDT2_ECHOS_SHOULD_MATCH_NIFTI_LENGTH` - EchoTime array length mismatch
2. `PDT2_FILE_SHOULD_HAVE_TWO_VOLUMES` - PDT2 volume count
3. `T1W_FILE_WITH_TOO_MANY_DIMENSIONS` - T1w dimension error

### ASL (Arterial Spin Labeling)
4. `ASLCONTEXT_TSV_NOT_CONSISTENT` - TSV/NIfTI volume mismatch
5. `BACKGROUND_SUPPRESSION_PULSE_NUMBER_NOT_CONSISTENT` - Pulse number mismatch
6. `BOLUS_CUT_OFF_DELAY_TIME_GREATER` - Delay time validation
7. `ECHO_TIME_NOT_CONSISTENT` - EchoTime/TSV mismatch
8. `FLIP_ANGLE_NOT_MATCHING_ASLCONTEXT_TSV` - FlipAngle/TSV mismatch
9. `FLIP_ANGLE_NOT_MATCHING_NIFTI` - FlipAngle/NIfTI mismatch
10. `LABELING_DURATION_GREATER` - Duration validation
11. `LABELING_DURATION_LENGTH_NOT_MATCHING_NIFTI` - Duration/NIfTI mismatch
12. `LABELLING_DURATION_NOT_MATCHING_ASLCONTEXT_TSV` - Duration/TSV mismatch
13. `M0Type_SET_INCORRECTLY` - M0Type configuration error
14. `M0Type_SET_INCORRECTLY_TO_ABSENT` - M0Type absent error
15. `M0Type_SET_INCORRECTLY_TO_ABSENT_IN_ASLCONTEXT` - M0Type/TSV conflict
16. `POST_LABELING_DELAY_GREATER` - PLD validation
17. `POST_LABELING_DELAY_NOT_MATCHING_ASLCONTEXT_TSV` - PLD/TSV mismatch
18. `POST_LABELING_DELAY_NOT_MATCHING_NIFTI` - PLD/NIfTI mismatch
19. `REPETITIONTIMEPREPARATION_NOT_MATCHING_ASLCONTEXT_TSV` - RepTime/TSV mismatch
20. `TOTAL_ACQUIRED_VOLUMES_NOT_CONSISTENT` - Volume count mismatch

### DWI (Diffusion Weighted Imaging)
21. `BVAL_MULTIPLE_ROWS` - bval file format error
22. `BVEC_NUMBER_ROWS` - bvec file format error
23. `DWI_MISSING_BVAL` - Missing bval file
24. `DWI_MISSING_BVEC` - Missing bvec file
25. `VOLUME_COUNT_MISMATCH` - NIfTI/bval/bvec mismatch

### Field Maps
26. `ECHOTIME1_2_DIFFERENCE_UNREASONABLE` - EchoTime difference validation

### EEG/MEG/iEEG
27. `BRAINVISION_LINKS_BROKEN` - BrainVision file links
28. `EXCESSIVE_COORDSYSTEM_SPECIFICITY` - Coordsystem entity usage
29. `EXCESSIVE_ELECTRODE_SPECIFICITY` - Electrodes entity usage
30. `REQUIRED_COORDSYSTEM` - Missing coordsystem file

### Dataset/Privacy
31. `AGE_89` - HIPAA privacy violation (ages 89+)
32. `AGE_UNITS` - Invalid age unit specification

### Functional MRI
33. `EVENTS_TSV_MISSING` - Missing events file for task scans

### Derivatives/Atlas
34. `ATLAS_DESCRIPTION_RECOMMENDED` - Missing atlas description
35. `ATLAS_DESCRIPTION_REQUIRED` - Required atlas description

## Structure Examples

### Knowledge Base Entry (Error)
```json
{
  "id": "kb_error_DWI_MISSING_BVAL",
  "knowledge_type": "Error",
  "issue_code": "DWI_MISSING_BVAL",
  "title": "DWI_MISSING_BVAL",
  "summary": "DWI scans must have corresponding bval file",
  "problem_definition": "DWI NIfTI file lacks associated bval gradient file",
  "severity": "error",
  "selectors": ["suffix == 'dwi'", "match(extension, '^\\.nii(\\.gz)?$')"],
  "assertions": ["'bval' in associations"],
  "schema_rule": "rules.checks.dwi.DWIMissingBval",
  "bids_version": "1.0.0+",
  "modality": "dwi",
  "legacy_issue_number": 33,
  "retrieval_text": "DWI_MISSING_BVAL error: DWI scans must have bval file. DWI suffix. Legacy issue 33."
}
```

### Knowledge Base Entry (Cause)
```json
{
  "id": "kb_error_DWI_MISSING_BVAL_cause",
  "knowledge_type": "ErrorCause",
  "issue_code": "DWI_MISSING_BVAL",
  "title": "Why DWI_MISSING_BVAL occurs",
  "causes": [
    {"cause": "File not copied", "description": "Required file not transferred with dataset"},
    {"cause": "Naming mismatch", "description": "Filename doesn't match BIDS naming convention"},
    {"cause": "Incomplete data transfer", "description": "Dataset transfer interrupted or incomplete"}
  ]
}
```

### Knowledge Base Entry (Resolution)
```json
{
  "id": "kb_error_DWI_MISSING_BVAL_fix",
  "knowledge_type": "ErrorResolution",
  "issue_code": "DWI_MISSING_BVAL",
  "title": "How to fix DWI_MISSING_BVAL",
  "resolution_steps": [
    {"step": 1, "action": "Locate missing file", "description": "Find the required file in your data"},
    {"step": 2, "action": "Rename correctly", "description": "Ensure filename follows BIDS convention"},
    {"step": 3, "action": "Place in correct location", "description": "Move file to proper BIDS directory structure"},
    {"step": 4, "action": "Re-validate", "description": "Run BIDS validator to confirm resolution"}
  ],
  "example": {
    "correct_structure": {
      "nifti": "sub-01_task-rest_dwi.nii.gz",
      "bval": "sub-01_task-rest_dwi.bval",
      "bvec": "sub-01_task-rest_dwi.bvec"
    }
  }
}
```

### Finetuning Dataset Entry
```json
{
  "prompt": "What is DWI_MISSING_BVAL?",
  "completion": "**What is the problem:**\nDWI_MISSING_BVAL is an error where DWI scan lacks associated bval gradient file.\n\n**Why it happened:**\n- File not copied\n- Naming mismatch\n- Incomplete data transfer\n\n**How to fix that:**\n1. Locate missing file\n2. Rename correctly\n3. Place in correct location\n4. Re-validate\n\n**Example:**\nCorrect structure:\n- sub-01_task-rest_dwi.nii.gz\n- sub-01_task-rest_dwi.bval\n- sub-01_task-rest_dwi.bvec\n\nBIDS 1.0.0+ | DWI | Error | Legacy 33"
}
```

## BIDS Version Tracking

### Versions Covered
- **1.0.0** (2016): Initial release, core modalities
- **1.1.0** (2017): PET, ASL
- **1.2.0** (2018): iEEG, NIRS initial
- **1.3.0** (2019): MRS, Microscopy
- **1.4.0** (2019): EEG improvements, Behavioral
- **1.5.0** (2020): Genetic info, Sample entity
- **1.6.0** (2021): NIRS full, Motion
- **1.7.0** (2022): Derivatives specification
- **1.8.0** (2022): MEG improvements
- **1.9.0** (2023-06): Privacy checks (AGE_89)
- **1.10.0** (2024-01): ASL validation, NIRS channels, AGE_UNITS
- **1.11.0** (2024-06): BIDS URIs, file references
- **1.11.3-dev**: Current development

### Schema Versions
- **1.0.0**: BIDS 1.9.0+
- **2.0.0**: BIDS 1.10.0+
- **2.1.0-dev**: BIDS 1.11.3-dev

## RAG Optimization

All entries include optimized `retrieval_text` fields:
- Concise (1-2 lines)
- Keyword-rich (issue code, severity, modality)
- Schema rule references
- Legacy issue numbers where applicable

## Usage

These files are ready for:
1. **RAG retrieval**: Use `knowledge_base.jsonl` for semantic search
2. **LLM finetuning**: Use `finetuning_dataset.jsonl` for supervised finetuning
3. **Validation assistance**: Query by issue code, modality, or severity

## Generation Script

Run `python generate_complete_datasets.py` to regenerate from source artifacts.
