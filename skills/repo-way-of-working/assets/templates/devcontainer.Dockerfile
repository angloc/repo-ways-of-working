FROM <base image of the main language profile>@<digest>
ENV DEDICATED_ENVIRONMENT=1
WORKDIR /workspace
COPY POLICY.md <files that the profiles say install reads> ./
RUN make install
