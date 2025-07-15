from insightface.app import FaceAnalysis

class FaceModel:
    def __init__(self):
        self.face_app = FaceAnalysis(name="buffalo_l", providers=["OpenVINOExecutionProvider", "CPUExecutionProvider"])
        self.face_app.prepare(ctx_id=0, det_thresh=0.6)

    def get_embedding(self, frame):
        faces = self.face_app.get(frame)
        boxes, embeddings = [], []
        for face in faces:
            if face.embedding is not None:
                boxes.append(face.bbox.astype(int).tolist())
                embeddings.append(face.embedding)
        return boxes, embeddings

def load_model():
    return FaceModel()
