"""HTTP and plan contracts for the fixed biological demo assets."""

import gzip
import hashlib
from pathlib import Path

import pytest
from sqlalchemy import select

from app.api.routes.samples import download_demo_fastq, download_garlic_demo_fastq
from app.core.config import Settings
from app.main import create_app
from app.models import Job, ReferenceGenome
from app.services import jobs, submissions


def test_demo_download_openapi_declares_bearer_and_gzip_attachment():
    operation = create_app(Settings(_env_file=None)).openapi()["paths"]["/samples/demo-fastq"]["get"]
    assert operation["security"] == [{"HTTPBearer": []}]
    assert "application/gzip" in operation["responses"]["200"]["content"]


def test_demo_download_returns_fixed_attachment_and_exact_asset(m8_case):
    case = m8_case
    reads = case.settings.reference_root / "ecoli-k12-mg1655/reads/SRR522156.fastq.gz"
    reads.parent.mkdir(parents=True)
    body = gzip.compress(b"@real-record-name\nACGT\n+\nIIII\n", mtime=0)
    reads.write_bytes(body)

    response = download_demo_fastq(1, case.settings)
    assert Path(response.path) == reads.resolve()
    assert response.media_type == "application/gzip"
    assert response.headers["content-disposition"] == 'attachment; filename="ecoli-k12-mg1655-demo.fastq.gz"'
    assert response.headers["cache-control"] == "private, no-store"
    assert hashlib.sha256(Path(response.path).read_bytes()).hexdigest() == hashlib.sha256(body).hexdigest()

    reads.unlink()
    reads.parent.rmdir()
    reads.parent.parent.rmdir()


def test_garlic_demo_download_returns_fixed_single_end_subset(m8_case):
    case = m8_case
    reads = case.settings.reference_root / "garlic-slaf/reads/SRR29359915_A23-27_R1_subset.fastq.gz"
    reads.parent.mkdir(parents=True)
    body = gzip.compress(b"@garlic-r1\nACGT\n+\nIIII\n", mtime=0)
    reads.write_bytes(body)

    response = download_garlic_demo_fastq(1, case.settings)
    assert Path(response.path) == reads.resolve()
    assert response.media_type == "application/gzip"
    assert response.headers["content-disposition"] == (
        'attachment; filename="allium-sativum-SRR29359915_A23-27_R1_subset.fastq.gz"'
    )
    assert response.headers["cache-control"] == "private, no-store"
    assert hashlib.sha256(Path(response.path).read_bytes()).hexdigest() == hashlib.sha256(body).hexdigest()

    reads.unlink()
    reads.parent.rmdir()
    reads.parent.parent.rmdir()


def test_garlic_demo_download_openapi_declares_bearer_auth(m8_case):
    operation = create_app(m8_case.settings).openapi()["paths"]["/samples/garlic-demo-fastq"]["get"]
    assert operation["security"] == [{"HTTPBearer": []}]
    assert "application/gzip" in operation["responses"]["200"]["content"]


def test_options_include_demo_metadata_and_hide_runtime_paths(m8_case):
    case = m8_case
    case.settings.pipeline_enabled = False
    directory = case.settings.reference_root / "ecoli-k12-mg1655"
    fasta = directory / "reference/NC_000913.3.fna"
    fasta.parent.mkdir(parents=True)
    fasta.write_text(">NC_000913.3 Escherichia coli str. K-12 substr. MG1655\nACGT\n")
    with case.factory.begin() as db:
        db.add(ReferenceGenome(
            id_reference_genome=7,
            nama_genom="Escherichia coli K-12 MG1655",
            versi="NC_000913.3 / GCF_000005845.2 ASM584v2",
            sumber="NCBI RefSeq; demo dataset SRR522156",
            path_fasta="ecoli-k12-mg1655/reference/NC_000913.3.fna",
            accession="NC_000913.3", strain="K-12 MG1655", is_demo=True,
            path_bowtie2_index="ecoli-k12-mg1655/index/NC_000913.3",
        ))
    result = jobs.analysis_options(case.factory, case.settings)
    row = next(item.model_dump() for item in result.references if item.id_reference_genome == 7)
    assert row == {
        "id_reference_genome": 7,
        "nama_genom": "Escherichia coli K-12 MG1655",
        "versi": "NC_000913.3 / GCF_000005845.2 ASM584v2",
        "sumber": "NCBI RefSeq; demo dataset SRR522156",
        "accession": "NC_000913.3",
        "strain": "K-12 MG1655",
        "is_demo": True,
        "deskripsi": None,
        "default_ploidy": 1,
    }
    assert "path_fasta" not in row and "path_bowtie2_index" not in row


def test_garlic_default_ploidy_and_missing_index_never_fall_back(m8_case):
    case = m8_case
    with case.factory.begin() as db:
        db.add(ReferenceGenome(
            id_reference_genome=7, nama_genom="Allium sativum (Garlic)", versi="Garlic.V2",
            sumber="SLAF-derived candidate reference", path_fasta="tiny.fa",
            accession="GCA_014155895.2", path_bowtie2_index=None,
            deskripsi="Kandidat SLAF, bukan full genome.",
        ))
    assert jobs.reference_default_ploidy("NC_000913.3") == 1
    assert jobs.reference_default_ploidy("GCA_014155895.2") == 2
    assert jobs.reference_default_ploidy("unknown") is None
    case.settings.pipeline_alignment_strategy = "bowtie2"
    unavailable = jobs.analysis_options(case.factory, case.settings)
    assert all(item.id_reference_genome != 7 for item in unavailable.references)
    settings = case.settings.model_copy(update={
        "pipeline_alignment_strategy": "bowtie2",
        "pipeline_alignment_adapter": Path("/bin/true"),
        "pipeline_bowtie2_executable": Path("/bin/true"),
        "pipeline_bowtie2_inspect_executable": Path("/bin/true"),
        "pipeline_nextflow_executable": Path("/bin/true"),
        "pipeline_fastp_executable": Path("/bin/true"),
        "pipeline_samtools_executable": Path("/bin/true"),
        "pipeline_bcftools_executable": Path("/bin/true"),
        "pipeline_bowtie2_index_prefix": case.settings.reference_root / "legacy-index",
    })
    request = case.request.model_copy(update={"id_reference_genome": 7, "execution_mode": "nextflow"})
    with case.factory() as db:
        try:
            jobs.build_plan(db, settings, 1, request)
        except Exception as error:
            assert "Explicit reference-confined" in str(error)
        else:
            raise AssertionError("Garlic incorrectly fell back to the global index.")


def test_options_return_garlic_metadata_and_diploid_default(m8_case):
    case = m8_case
    case.settings.pipeline_enabled = False
    with case.factory.begin() as db:
        db.add(ReferenceGenome(
            id_reference_genome=8, nama_genom="Allium sativum (Garlic)", versi="Garlic.V2",
            sumber="NCBI Assembly GCA_014155895.2; SLAF-derived candidate reference",
            path_fasta="tiny.fa", accession="GCA_014155895.2", is_demo=True,
            path_bowtie2_index="garlic-slaf/index/garlic_slaf_index",
            deskripsi="Kandidat SLAF, bukan full genome.",
        ))
    result = jobs.analysis_options(case.factory, case.settings)
    garlic = next(item for item in result.references if item.id_reference_genome == 8)
    assert garlic.default_ploidy == 2
    assert garlic.accession == "GCA_014155895.2"
    assert garlic.deskripsi == "Kandidat SLAF, bukan full genome."
    assert "path_fasta" not in garlic.model_dump()


def test_submission_preflight_rejects_missing_reference_index(m8_case):
    from app.services.pipeline import PipelineUnavailable

    case = m8_case
    settings = case.settings.model_copy(update={
        "pipeline_alignment_strategy": "bowtie2",
        "pipeline_alignment_adapter": Path("/bin/true"),
        "pipeline_bowtie2_executable": Path("/bin/true"),
        "pipeline_bowtie2_inspect_executable": Path("/bin/true"),
        "pipeline_nextflow_executable": Path("/bin/true"),
        "pipeline_fastp_executable": Path("/bin/true"),
        "pipeline_samtools_executable": Path("/bin/true"),
        "pipeline_bcftools_executable": Path("/bin/true"),
    })
    request = case.request.model_copy(update={"execution_mode": "nextflow", "alignment_strategy": "bowtie2"})
    with pytest.raises(PipelineUnavailable, match="reference FASTA and Bowtie2 index failed preflight"):
        submissions.preflight(case.factory, settings, 1, request)


def test_job_plan_uses_selected_reference_specific_index(m8_case):
    case = m8_case
    root = case.settings.reference_root / "ecoli-k12-mg1655"
    fasta = root / "reference/NC_000913.3.fna"
    fasta.parent.mkdir(parents=True)
    fasta.write_text(">NC_000913.3\nACGT\n")
    selected_prefix = root / "index/NC_000913.3"
    selected_prefix.parent.mkdir(parents=True)
    for suffix in ("1", "2", "3", "4", "rev.1", "rev.2"):
        Path(f"{selected_prefix}.{suffix}.bt2").write_bytes(b"non-empty test index file")
    global_prefix = case.settings.reference_root / "legacy-index"
    for suffix in ("1", "2", "3", "4", "rev.1", "rev.2"):
        Path(f"{global_prefix}.{suffix}.bt2").write_bytes(b"legacy configured test index")
    with case.factory.begin() as db:
        db.add(ReferenceGenome(
            id_reference_genome=7,
            nama_genom="Escherichia coli K-12 MG1655",
            path_fasta="ecoli-k12-mg1655/reference/NC_000913.3.fna",
            accession="NC_000913.3", strain="K-12 MG1655", is_demo=True,
            path_bowtie2_index="ecoli-k12-mg1655/index/NC_000913.3",
        ))
    settings = case.settings.model_copy(update={
        "pipeline_alignment_strategy": "bowtie2",
        "pipeline_bowtie2_index_prefix": global_prefix,
        "pipeline_alignment_adapter": Path("/bin/true"),
        "pipeline_bowtie2_executable": Path("/bin/true"),
        "pipeline_bowtie2_inspect_executable": Path("/bin/true"),
        "pipeline_nextflow_executable": Path("/bin/true"),
        "pipeline_fastp_executable": Path("/bin/true"),
        "pipeline_samtools_executable": Path("/bin/true"),
        "pipeline_bcftools_executable": Path("/bin/true"),
    })
    request = case.request.model_copy(update={"id_reference_genome": 7, "execution_mode": "nextflow"})
    with case.factory() as db:
        plan = jobs.build_plan(db, settings, 1, request)
    assert plan.reference == fasta.resolve()
    assert plan.bowtie2_index_prefix == selected_prefix
    assert plan.bowtie2_index_prefix != global_prefix
    queued = jobs.create_job(case.factory, settings, 1, request)
    with case.factory() as db:
        stored = db.scalar(select(Job).where(Job.id_job == queued.id_job))
        assert stored.id_reference_genome == 7
        assert stored.parameter_pipeline["request"]["id_reference_genome"] == 7
        assert stored.parameter_pipeline["reference"] == str(fasta.resolve())
        assert stored.parameter_pipeline["bowtie2_index_prefix"] == str(selected_prefix)
