from .errors import DecodeError


class BinaryReader:
    """Read immutable binary data without exposing it in errors."""

    def __init__(self, data: bytes) -> None:
        self._data = data
        self._offset = 0

    @property
    def offset(self) -> int:
        return self._offset

    @property
    def remaining(self) -> int:
        return len(self._data) - self._offset

    def seek(self, offset: int) -> None:
        if not 0 <= offset <= len(self._data):
            raise DecodeError("Offset outside binary data")
        self._offset = offset

    def read(self, size: int) -> bytes:
        if not 0 <= size <= self.remaining:
            raise DecodeError("Read outside binary data")
        start = self._offset
        self._offset += size
        return self._data[start : self._offset]

    def u8(self) -> int:
        return self.read(1)[0]

    def u16(self) -> int:
        return int.from_bytes(self.read(2), "little")

    def u32(self) -> int:
        return int.from_bytes(self.read(4), "little")
