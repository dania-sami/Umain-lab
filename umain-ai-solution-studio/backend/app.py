from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from typing import List, Dict
import json
import re

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / 'static'
DATA_DIR = BASE_DIR / 'data'

app = FastAPI(title='Umain AI Solution Studio', version='1.0.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

class AnalysisRequest(BaseModel):
    client_name: str
    industry: str
    challenge: str
    data_sources: str = ''
    success_metric: str = ''
    risk_tolerance: str = 'medium'


def load_examples() -> List[Dict]:
    path = DATA_DIR / 'examples.json'
    if not path.exists():
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def text_score(text: str, keywords: List[str]) -> int:
    lowered = text.lower()
    return sum(1 for kw in keywords if kw in lowered)


def suitability_assessment(challenge: str, data_sources: str) -> Dict:
    ai_positive = [
        'summar', 'classif', 'extract', 'search', 'recommend', 'forecast', 'predict',
        'chat', 'assistant', 'documents', 'emails', 'support', 'knowledge', 'matching'
    ]
    rule_based = [
        'approval', 'fixed rules', 'hard rules', 'simple logic', 'if else', 'deterministic',
        'threshold', 'exact calculation'
    ]
    data_positive = ['crm', 'support tickets', 'documents', 'pdf', 'emails', 'transcripts', 'knowledge base', 'database']

    ai_score = text_score(challenge, ai_positive) + text_score(data_sources, data_positive)
    rule_score = text_score(challenge, rule_based)

    if ai_score >= 3 and rule_score == 0:
        verdict = 'Strong AI fit'
        confidence = 88
        why = 'The problem appears language-heavy, ambiguous, and benefits from reasoning over mixed data sources.'
    elif ai_score >= 2 and rule_score <= 1:
        verdict = 'Hybrid solution recommended'
        confidence = 76
        why = 'AI can add value, but some parts should remain deterministic for reliability and cost control.'
    else:
        verdict = 'Prefer deterministic software first'
        confidence = 69
        why = 'The use case looks better suited to business rules, fixed workflows, or conventional automation.'

    return {'verdict': verdict, 'confidence': confidence, 'why': why}


def discovery_agent(payload: AnalysisRequest) -> Dict:
    suitability = suitability_assessment(payload.challenge, payload.data_sources)
    user_needs = []
    ch = payload.challenge.lower()
    if any(w in ch for w in ['support', 'service', 'ticket']):
        user_needs.extend(['reduce manual triage', 'faster response quality', 'auditability'])
    if any(w in ch for w in ['document', 'contract', 'policy', 'knowledge']):
        user_needs.extend(['grounded retrieval', 'citation support', 'document traceability'])
    if any(w in ch for w in ['predict', 'forecast', 'demand', 'risk']):
        user_needs.extend(['historical data quality', 'monitoring drift', 'decision thresholds'])
    if not user_needs:
        user_needs = ['clear problem framing', 'measurable business outcome', 'human-in-the-loop fallback']

    return {
        'agent': 'Discovery Agent',
        'summary': f"For {payload.client_name}, the main opportunity is to turn '{payload.challenge}' into a measurable product workflow.",
        'needs': user_needs[:3],
        'suitability': suitability,
    }


def architecture_agent(payload: AnalysisRequest) -> Dict:
    examples = load_examples()
    challenge = payload.challenge.lower()
    architecture = {
        'ingestion': 'Batch and event-based ingestion from APIs, documents, and operational databases',
        'processing': 'Structured preprocessing, quality validation, and feature/context preparation',
        'application': 'Model gateway with retrieval, fallback logic, and human review for uncertain outputs',
        'monitoring': 'Latency, error rate, confidence thresholds, user feedback, and output quality tracking'
    }
    if any(x in challenge for x in ['document', 'policy', 'contract', 'knowledge']):
        architecture['application'] = 'RAG workflow with retrieval, ranking, grounded responses, and user-facing source transparency'
    elif any(x in challenge for x in ['forecast', 'predict', 'risk', 'demand']):
        architecture['application'] = 'Hybrid predictive pipeline with model scoring, thresholding, and analyst review for exceptions'

    similar = [e for e in examples if e['category'].lower() in challenge or e['industry'].lower() == payload.industry.lower()][:2]
    return {
        'agent': 'Architecture Agent',
        'recommended_stack': architecture,
        'similar_patterns': similar,
    }


def ux_risk_agent(payload: AnalysisRequest) -> Dict:
    challenge = payload.challenge.lower()
    risks = [
        {'title': 'Hallucination risk', 'mitigation': 'Ground responses in validated sources and surface confidence/fallbacks'},
        {'title': 'Silent failure risk', 'mitigation': 'Route low-confidence cases to review and log failure reasons'},
        {'title': 'User trust risk', 'mitigation': 'Design for transparency, editable outputs, and clear system boundaries'},
    ]
    if any(x in challenge for x in ['support', 'customer', 'ticket']):
        risks.append({'title': 'Tone and policy risk', 'mitigation': 'Constrain outputs with policy-aware templates and approval flows'})
    if any(x in challenge for x in ['predict', 'score', 'risk']):
        risks.append({'title': 'Bias and drift risk', 'mitigation': 'Monitor distribution shifts and review performance by segment'})

    return {
        'agent': 'UX & Risk Agent',
        'top_risks': risks[:4],
        'ux_note': 'The product should reveal uncertainty gracefully instead of pretending to be certain.'
    }


def delivery_agent(payload: AnalysisRequest) -> Dict:
    roadmap = [
        {'phase': 'Phase 1', 'goal': 'Validate problem framing and data access', 'duration': '1 to 2 weeks'},
        {'phase': 'Phase 2', 'goal': 'Ship MVP with instrumentation and feedback capture', 'duration': '2 to 4 weeks'},
        {'phase': 'Phase 3', 'goal': 'Improve quality, monitor failure cases, and scale usage', 'duration': '4 to 6 weeks'},
    ]
    metrics = [
        payload.success_metric or 'Reduce manual handling time by 30 percent',
        'Achieve response acceptance rate above 80 percent',
        'Keep critical failure rate below 5 percent',
        'Track latency and cost per workflow',
    ]
    return {
        'agent': 'Delivery Agent',
        'roadmap': roadmap,
        'success_metrics': metrics,
    }


@app.get('/')
def root():
    return FileResponse(STATIC_DIR / 'index.html')


@app.get('/api/health')
def health():
    return {'status': 'ok', 'message': 'Umain AI Solution Studio is running'}


@app.post('/api/analyze')
def analyze(payload: AnalysisRequest):
    discovery = discovery_agent(payload)
    architecture = architecture_agent(payload)
    ux = ux_risk_agent(payload)
    delivery = delivery_agent(payload)

    return {
        'overview': {
            'client_name': payload.client_name,
            'industry': payload.industry,
            'challenge': payload.challenge,
        },
        'agents': [discovery, architecture, ux, delivery],
        'recommended_decision': discovery['suitability']['verdict'],
        'confidence': discovery['suitability']['confidence'],
    }


app.mount('/', StaticFiles(directory=STATIC_DIR, html=True), name='static')

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('app:app', host='0.0.0.0', port=8000, reload=False)
