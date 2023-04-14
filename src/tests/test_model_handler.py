import pytest

from src.model_handler import ModelHandler

@pytest.fixture(scope='module')
def model_handler():
    return ModelHandler()

def test_preprocess(model_handler):
    import cv2
    import numpy as np
    img = np.random.randint(0, 256, size=(480, 640, 3), dtype=np.uint8)
    preprocessed_img = model_handler.preprocess(img)
    assert preprocessed_img.shape == (1, 224, 224, 3)
    assert preprocessed_img.dtype == np.float32
    assert np.min(preprocessed_img) >= -0.5
    assert np.max(preprocessed_img) <= 0.5

def test_postprocess(model_handler):
    import numpy as np
    output_data = np.random.rand(1, 1000)
    confidence, label = model_handler.postprocess(output_data)
    assert isinstance(confidence, float)
    assert isinstance(label, int)
    assert 0 <= confidence <= 1
    assert 0 <= label < 1000
