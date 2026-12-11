"""Optional on-device model, no automatic downloads or remote code."""
import os
from functools import lru_cache
@lru_cache(maxsize=1)
def model():
 from sentence_transformers import SentenceTransformer
 return SentenceTransformer(os.environ['CAREERLINT_EMBEDDING_PATH'],local_files_only=True,trust_remote_code=False)
def relevance(resume,job):
 if not os.getenv('CAREERLINT_EMBEDDING_PATH'): return None
 try:
  import numpy as np
  def chunks(t):
   words=t.split(); return [' '.join(words[i:i+180]) for i in range(0,min(len(words),3600),180)] or ['']
  a=model().encode(chunks(resume),normalize_embeddings=True); b=model().encode(chunks(job),normalize_embeddings=True)
  return round(float(np.clip((b@a.T).max(axis=1).mean(),0,1))*100,1)
 except Exception: return None
