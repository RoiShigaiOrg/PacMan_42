from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn


COMMENT: str = "#"
WHITESPACE: str = " \t\n\r"
DIGITS: str = "0123456789."

LITERALS: dict[str, Any] = {"true": True, "false": False, "null": None}


class JsonHandlerError(ValueError):
    """ Error raised when a JSON text cannot be read """

    def __init__(self, message: str,
                 text: str = "", position: int = 0) -> None:
        """Init Method: add the line and the column to the message.

        Args:
            message (str): Error message to report.
            text (str): Text to process or display.
            position (int): Position to use.

        Returns:
            None: This method does not return a value.
        """
        self.line = text.count("\n", 0, position) + 1
        self.column = position - (text.rfind("\n", 0, position) + 1) + 1
        super().__init__(
            f"{message}: line {self.line} column {self.column}")


@dataclass(frozen=True)
class _Comment:
    start: int
    end: int
    line: int


class JsonHandler():

    @staticmethod
    def load(path: Path | str) -> Any:
        """Read a JSON file (comments allowed).

        Args:
            path (Path | str): Path to the resource.

        Returns:
            Any: Read a JSON file (comments allowed).
        """
        with open(path, "r", encoding="utf-8") as file:
            return JsonHandler.loads(file.read())

    @staticmethod
    def loads(text: str) -> Any:
        """Read a JSON text (comments allowed).

        Args:
            text (str): Text to process or display.

        Returns:
            Any: Read a JSON text (comments allowed).
        """
        parser = _Parser(text)
        value = parser.parse_value()
        parser.skip_blank()
        if not parser.at_end():
            parser.error("Extra data after the JSON value")
        return value

    @staticmethod
    def dump(data: Any, path: Path,  indent: int = 4) -> None:
        """Write data to a JSON file.

        Args:
            data (Any): Data to process or store.
            path (Path): Path to the resource.
            indent (int): Indentation width to use.

        Returns:
            None: This method does not return a value.
        """
        write = Writer
        with open(path, "w", encoding="utf-8") as file:
            file.write(write._write(data, indent, 0) + "\n")

    @staticmethod
    def dumps(data: Any, indent: int = 4) -> str:
        """Data to a JSON text.

        Args:
            data (Any): Data to process or store.
            indent (int): Indentation width to use.

        Returns:
            str: Serialized JSON text.
        """
        write = Writer
        return write._write(data, indent, 0)

    @staticmethod
    def update(path: Path | str, data: Any) -> None:
        """Update existing JSON values without rewriting comments or layout.

        Args:
            path (Path | str): Path to the resource.
            data (Any): Data to process or store.

        Returns:
            None: This method does not return a value.
        """
        file_path = Path(path)
        text = file_path.read_text(encoding="utf-8")
        parser = _Parser(text)
        current = parser.parse_value()
        parser.skip_blank()
        if not parser.at_end():
            parser.error("Extra data after the JSON value")

        edits = JsonHandler._value_edits(current, data, (), parser)
        for start, end, replacement in sorted(
                edits, key=lambda edit: edit[0], reverse=True):
            text = text[:start] + replacement + text[end:]
        if edits:
            file_path.write_text(text, encoding="utf-8")

    @staticmethod
    def _value_edits(
            current: Any,
            updated: Any,
            path: tuple[str | int, ...],
            parser: _Parser,
    ) -> list[tuple[int, int, str]]:
        """Return leaf-value edits, leaving container comments in place."""
        if isinstance(current, dict) and isinstance(updated, dict):
            if current.keys() != updated.keys():
                raise JsonHandlerError(
                    "Cannot change JSON object keys while preserving comments"
                )
            edits: list[tuple[int, int, str]] = []
            for key, value in current.items():
                edits.extend(JsonHandler._value_edits(
                    value, updated[key], (*path, key), parser
                ))
            return edits

        if (
                isinstance(current, (list, tuple))
                and isinstance(updated, (list, tuple))
        ):
            if len(current) != len(updated):
                raise JsonHandlerError(
                    "Cannot change JSON array length while preserving comments"
                )
            edits = []
            for index, value in enumerate(current):
                edits.extend(JsonHandler._value_edits(
                    value, updated[index], (*path, index), parser
                ))
            return edits

        if (
                isinstance(current, (dict, list, tuple))
                or isinstance(updated, (dict, list, tuple))
        ):
            raise JsonHandlerError(
                "Cannot change JSON container types while preserving comments"
            )
        if type(current) is type(updated) and current == updated:
            return []

        span = parser.value_spans.get(path)
        if span is None:
            raise JsonHandlerError("Cannot locate a JSON value to update")
        start, end = span
        overlapping_comment = next(
            (
                comment
                for comment in parser.comments
                if start < comment.end and end > comment.start
            ),
            None,
        )
        if overlapping_comment is not None:
            raise JsonHandlerError(
                "Cannot replace a value that contains a comment on line "
                f"{overlapping_comment.line}"
            )
        return [(start, end, Writer._write(updated, None, 0))]


class _Parser():
    def __init__(self, text: str) -> None:
        """Initialize the _Parser.

        Args:
            text (str): Text to process or display.

        Returns:
            None: This method does not return a value.
        """
        self.text = text
        self.pos = 0
        self.value_spans: dict[tuple[str | int, ...], tuple[int, int]] = {}
        self.comments: list[_Comment] = []

    def error(self, message: str) -> NoReturn:
        """Raise an error for error.

        Args:
            message (str): Error message to report.

        Returns:
            NoReturn: This method raises an error and does not return.
        """
        raise JsonHandlerError(message, self.text, self.pos)

    def at_end(self) -> bool:
        """Return whether the parser has reached the end of its input.

        Returns:
            bool: Whether the operation succeeded.
        """
        return self.pos >= len(self.text)

    def expect(self, char: str) -> None:
        """Require expect.

        Args:
            char (str): Character to look up or draw.

        Returns:
            None: This method does not return a value.
        """
        self.skip_blank()
        if self.peek() != char:
            self.error(f"Expecting '{char}'")
        self.pos += 1

    def peek(self) -> str:
        """Return the peek.

        Returns:
            str: the peek.
        """
        return "" if self.at_end() else self.text[self.pos]

    def parse_value(self, path: tuple[str | int, ...] = ()) -> Any:
        """Read any JSON value, depending on its first character.

        Args:
            path (tuple[str | int, ...]): Path to the resource.

        Returns:
            Any: Read any JSON value, depending on its first character.
        """
        self.skip_blank()
        start = self.pos
        char = self.peek()
        value: Any
        if char == "{":
            value = self.parse_obj(path)
        elif char == "[":
            value = self.parse_array(path)
        elif char == '"':
            value = self.parse_string()
        elif char != "" and char in "-0123456789":
            value = self.parse_number()
        else:
            for word, literal in LITERALS.items():
                if self.text.startswith(word, self.pos):
                    self.pos += len(word)
                    value = literal
                    break
            else:
                self.error("Expecting a value")
        self.value_spans[path] = (start, self.pos)
        return value

    def parse_obj(self, path: tuple[str | int, ...]) -> dict[str, Any]:
        """Parse dict value to format dict.

        Args:
            path (tuple[str | int, ...]): Path to the resource.

        Returns:
            dict[str, Any]: Parsed dict value to format dict.
        """
        result: dict[str, Any] = {}
        self.pos += 1
        self.skip_blank()
        if self.peek() == "}":
            self.pos += 1
            return result
        while True:
            self.skip_blank()
            if self.peek() != '"':
                self.error("Expecting a property name in double quotes")
            key = self.parse_string()
            self.expect(":")
            result[key] = self.parse_value((*path, key))
            self.skip_blank()
            if self.peek() == ",":
                self.pos += 1
                continue
            if self.peek() == "}":
                self.pos += 1
                return result
            self.error("Expecting ',' or '}'")

    def parse_array(self, path: tuple[str | int, ...]) -> list[Any]:
        """Parse array value to format array.

        Args:
            path (tuple[str | int, ...]): Path to the resource.

        Returns:
            list[Any]: Parsed array value to format array.
        """
        result: list[Any] = []
        self.pos += 1
        self.skip_blank()
        if self.peek() == "]":
            self.pos += 1
            return result
        while True:
            result.append(self.parse_value((*path, len(result))))
            self.skip_blank()
            if self.peek() == ",":
                self.pos += 1
                continue
            if self.peek() == "]":
                self.pos += 1
                return result
            self.error("Expecting ',' or ']'")

    def parse_string(self) -> str:
        """Parse string value to format string.

        Returns:
            str: Parsed string value to format string.
        """
        self.pos += 1
        start = self.pos
        while True:
            if self.at_end():
                self.error("Unterminated string")
            char = self.peek()
            if char == '"':
                self.pos += 1
                return self.text[start:self.pos - 1]
            if char == "\\":
                self.error("Escapes are not supported")
            if char == "\n":
                self.error("Unterminated string")
            self.pos += 1

    def parse_number(self) -> int | float:
        """Parse number value to format number.

        Returns:
            int | float: Parsed number value to format number.
        """
        start = self.pos
        if self.peek() == "-":
            self.pos += 1
        while self.peek() != "" and self.peek() in DIGITS:
            self.pos += 1
        number = self.text[start:self.pos]
        try:
            return float(number) if "." in number else int(number)
        except ValueError:
            self.pos = start
            self.error(f"Invalid number '{number}'")

    def skip_blank(self) -> None:
        """Skip the whitespace and the comments.

        Returns:
            None: This method does not return a value.
        """
        while not self.at_end():
            char = self.text[self.pos]
            if char in WHITESPACE:
                self.pos += 1
            elif char == COMMENT:
                line_start = self.text.rfind("\n", 0, self.pos) + 1
                if self.text[line_start:self.pos].strip():
                    return
                end = self.text.find("\n", self.pos)
                if end == -1:
                    end = len(self.text)
                self.comments.append(_Comment(
                    self.pos,
                    end,
                    self.text.count("\n", 0, self.pos) + 1,
                ))
                self.pos = end
            else:
                return


class Writer:

    @staticmethod
    def _write_string(text: str) -> str:
        """A Python string as a JSON string."""
        if '"' in text or "\\" in text or "\n" in text:
            raise JsonHandlerError(f"Cannot write the string {text!r}")
        return f'"{text}"'

    @staticmethod
    def _write(data: Any, indent: int | None, level: int) -> str:
        """Any supported value as JSON text, level = nesting depth."""
        if data is None:
            return "null"
        if data is True:
            return "true"
        if data is False:
            return "false"
        if isinstance(data, (int, float)):
            return repr(data)
        if isinstance(data, str):
            return Writer._write_string(data)
        if isinstance(data, dict):
            items = [f"{Writer._write_string(str(key))}: "
                     f"{Writer._write(value, indent, level + 1)}"
                     for key, value in data.items()]
            return Writer._join(items, "{", "}", indent, level)
        if isinstance(data, (list, tuple)):
            items = [Writer._write(value, indent, level + 1) for value in data]
            return Writer._join(items, "[", "]", indent, level)
        raise JsonHandlerError(
            f"{type(data).__name__} cannot be written in JSON", )

    @staticmethod
    def _join(items: list[str], opening: str, closing: str,
              indent: int | None, level: int) -> str:
        """Put the items between the brackets, on one line or indented."""
        if not items:
            return opening + closing
        if indent is None:
            return opening + ", ".join(items) + closing
        inner = "\n" + " " * (indent * (level + 1))
        outer = "\n" + " " * (indent * level)
        return opening + inner + ("," + inner).join(items) + outer + closing
