"""Clean, refactored example demonstrating best practices.

This module provides a demonstration of well-structured Python code
following SOLID principles and comprehensive documentation.
"""

import sys
from pathlib import Path
from dataclasses import dataclass
from typing import List


@dataclass
class DataPoint:
    """Represents a single data point with three coordinates."""
    x: float
    y: float
    z: float


class DataProcessor:
    """Processes data points according to coordinate signs.

    This class follows the Single Responsibility Principle by focusing
    solely on data processing logic.
    """

    def process_triplets(
        self,
        x_values: List[float],
        y_values: List[float],
        z_values: List[float]
    ) -> List[float]:
        """Process triplets of values based on their sign combinations.

        Args:
            x_values: List of x coordinates.
            y_values: List of y coordinates.
            z_values: List of z coordinates.

        Returns:
            List of processed results.

        Raises:
            ValueError: If input lists have different lengths.
        """
        if len(x_values) != len(y_values) or len(y_values) != len(z_values):
            raise ValueError("All input lists must have the same length")

        results = []
        for x, y, z in zip(x_values, y_values, z_values):
            result = self._compute_based_on_signs(x, y, z)
            results.append(result)

        return results

    def _compute_based_on_signs(self, x: float, y: float, z: float) -> float:
        """Compute result based on sign of each coordinate.

        Args:
            x: X coordinate value.
            y: Y coordinate value.
            z: Z coordinate value.

        Returns:
            Computed result based on sign pattern.
        """
        if x > 0 and y > 0 and z > 0:
            return x + y + z
        elif x > 0 and y > 0 and z <= 0:
            return x + y - z
        elif x > 0 and y <= 0 and z > 0:
            return x - y + z
        elif x > 0 and y <= 0 and z <= 0:
            return x - y - z
        elif x <= 0 and y > 0 and z > 0:
            return -x + y + z
        elif x <= 0 and y > 0 and z <= 0:
            return -x + y - z
        elif x <= 0 and y <= 0 and z > 0:
            return -x - y + z
        else:
            return -x - y - z


class DataHandler:
    """Manages data storage, processing, and file I/O.

    This class follows the Single Responsibility Principle by managing
    data-related operations in a cohesive manner.
    """

    def __init__(self) -> None:
        """Initialize the DataHandler with empty storage."""
        self.data: List[float] = []
        self.results: List[float] = []
        self._processor = DataProcessor()

    def add(self, value: float) -> None:
        """Add a value to the data storage.

        Args:
            value: Numeric value to add.
        """
        self.data.append(value)

    def load_from_file(self, file_path: Path) -> None:
        """Load numeric data from a text file.

        Args:
            file_path: Path to the input file.

        Raises:
            FileNotFoundError: If the file doesn't exist.
            ValueError: If the file contains invalid data.
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")

        self.data = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                stripped = line.strip()
                if stripped:
                    try:
                        self.data.append(float(stripped))
                    except ValueError:
                        raise ValueError(
                            f"Invalid number on line {line_num}: {stripped}"
                        )

    def process_data(self) -> List[float]:
        """Process stored data by doubling each value.

        Returns:
            List of processed results.
        """
        self.results = [value * 2 for value in self.data]
        return self.results

    def save_to_file(self, file_path: Path) -> None:
        """Save results to a text file.

        Args:
            file_path: Path to the output file.
        """
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            for result in self.results:
                f.write(f"{result}\n")

    def get_data(self) -> List[float]:
        """Get a copy of the stored data.

        Returns:
            Copy of the data list.
        """
        return self.data.copy()

    def get_results(self) -> List[float]:
        """Get a copy of the processed results.

        Returns:
            Copy of the results list.
        """
        return self.results.copy()

    def clear(self) -> None:
        """Clear all stored data and results."""
        self.data.clear()
        self.results.clear()


def main(input_path: str = "input.txt", output_path: str = "output.txt") -> None:
    """Main entry point for data processing.

    Args:
        input_path: Path to the input data file.
        output_path: Path for the output results file.
    """
    handler = DataHandler()

    input_file = Path(input_path)
    handler.load_from_file(input_file)

    handler.process_data()

    output_file = Path(output_path)
    handler.save_to_file(output_file)

    print(f"Processed {len(handler.get_results())} records")
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()
