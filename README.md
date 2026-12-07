# Resume Parsing NLP Application

## Run
    pip install -r requirements.txt
    python app.py          # then open http://127.0.0.1:5000

Command line: `python resume_parser.py sample_resume.txt sample_job.txt`

## Objective
Extract structured information from resumes and compare them with a job description.

## Pipeline
1. Text extraction from PDF, DOCX or TXT
2. Section segmentation using heading keywords
3. Entity extraction: regular expressions (email, phone), heuristic (name)
4. Skill extraction: dictionary-based n-gram matching
5. Job matching: stop-word removal, TF-IDF (unigrams and bigrams), cosine similarity

## Limitations
- The name is guessed from the first lines of the resume.
- Only skills in the SKILLS list are detected.
- Phone pattern covers Indian mobile numbers.
- Scanned or multi-column resumes may parse badly.
- TF-IDF compares words, not meaning, so similarity scores are often low.

## Future work
Named entity recognition with spaCy, sentence embeddings, ranking many resumes.
