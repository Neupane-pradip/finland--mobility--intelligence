import os
import sys

import pytest
from pyspark.sql import SparkSession

# On Windows, Spark's workers would otherwise find the Microsoft Store "python".
# sys.executable = the Python running pytest, i.e. your .venv one.
os.environ["PYSPARK_PYTHON"] = sys.executable


# A fixture is something tests ask for by name: a test with a "spark" argument gets this.
# scope="session": start Spark once (~20 s) and share it with every test.
@pytest.fixture(scope="session")
def spark():
    # local[1] = Spark on this machine with 1 core; plenty for a few rows.
    session = SparkSession.builder.master("local[1]").getOrCreate()
    # Tests run at the yield; after the last one, Spark is shut down.
    yield session
    session.stop()