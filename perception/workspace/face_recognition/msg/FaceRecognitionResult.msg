# Single face recognition result
string name              # Name of recognized person ("Unknown" if not recognized)
float32 similarity       # Cosine similarity score (0.0 - 1.0)
int32[4] bbox            # Bounding box [x1, y1, x2, y2]
bool is_known            # True if face matches known person above threshold
