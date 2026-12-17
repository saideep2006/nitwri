"""Research boundary for the upstream ShapeShifter implementation.

Upstream: https://github.com/shangtse/robust-physical-attack (BSD-3-Clause).
It uses the TensorFlow Object Detection API, patched Lucid, protobuf compilation,
and a Python 3.6 era environment. This application uses Torchvision/PyTorch and
does not vendor or adapt upstream code. The original attack is unavailable here.
"""
def status():
    return {"available": False, "status": "experimental_unavailable", "reason": "Original ShapeShifter depends on a legacy TensorFlow Object Detection API and patched Lucid stack, separate from the Torchvision detector. No attack implementation has been adapted or validated."}

