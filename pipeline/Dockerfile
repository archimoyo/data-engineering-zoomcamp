# base Docker image that we will build on
FROM python:3.13.11-slim

## set up our image by installing prerequisites; pandas in this case
# RUN pip install pandas pyarrow

# Copy uv binary from official uv image (multi-stage build pattern)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

# set up the working directory inside the container
WORKDIR /code
# Place executables in the environment at the front of the path
ENV PATH="/code/.venv/bin:$PATH"

COPY pyproject.toml .python-version uv.lock ./

# install dependencies from the uv.lock file
RUN uv sync --locked

# copy the script to the container. 1st name is source file, 2nd is destination
COPY pipeline.py .

# define what to do first when the container runs
ENTRYPOINT ["python", "pipeline.py"]