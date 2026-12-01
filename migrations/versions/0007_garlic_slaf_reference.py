"""Register the Garlic.V2 SLAF-derived candidate reference."""

from alembic import op
from alembic.util import CommandError
import sqlalchemy as sa


revision = "0007_garlic_slaf_reference"
down_revision = "0006_ecoli_biological_demo"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("reference_genome", sa.Column("deskripsi", sa.Text(), nullable=True), schema="public")
    op.execute("""
        INSERT INTO public.reference_genome
            (nama_genom, versi, sumber, path_fasta, accession, strain, is_demo,
             path_bowtie2_index, deskripsi)
        SELECT
            'Allium sativum (Garlic)',
            'Garlic.V2',
            'NCBI Assembly GCA_014155895.2; SLAF-derived candidate reference',
            'garlic-slaf/reference/garlic_slaf_candidates.fa',
            'GCA_014155895.2',
            NULL,
            TRUE,
            'garlic-slaf/index/garlic_slaf_index',
            'Kandidat reference berbasis SLAF hasil digest in silico HaeIII dan ScaI; bukan full genome Garlic.'
        WHERE NOT EXISTS (
            SELECT 1 FROM public.reference_genome WHERE accession = 'GCA_014155895.2'
        )
    """)


def downgrade():
    raise CommandError("Automatic Garlic reference downgrade is disabled; preserve existing Jobs and data.")
