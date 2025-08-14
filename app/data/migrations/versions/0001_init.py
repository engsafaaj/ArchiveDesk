from alembic import op
import sqlalchemy as sa
revision='0001_init'
down_revision=None
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('documents', sa.Column('id',sa.String,primary_key=True), sa.Column('title',sa.String,nullable=False), sa.Column('document_number',sa.String), sa.Column('document_date',sa.Date), sa.Column('sender',sa.String), sa.Column('recipient',sa.String), sa.Column('description',sa.String), sa.Column('status',sa.String,nullable=False,server_default='New'), sa.Column('priority',sa.String,nullable=False,server_default='Normal'), sa.Column('tags_csv',sa.String), sa.Column('created_at',sa.DateTime,nullable=False), sa.Column('updated_at',sa.DateTime,nullable=False), sa.Column('added_by',sa.String), sa.Column('last_edited_by',sa.String), sa.Column('is_deleted',sa.Boolean,nullable=False,server_default=sa.text('0')))
    op.create_table('document_files', sa.Column('id',sa.String,primary_key=True), sa.Column('document_id',sa.String,sa.ForeignKey('documents.id',ondelete='CASCADE')), sa.Column('original_file_name',sa.String,nullable=False), sa.Column('mime_type',sa.String,nullable=False), sa.Column('extension',sa.String,nullable=False), sa.Column('file_size_bytes',sa.Integer,nullable=False), sa.Column('sha256',sa.String,nullable=False), sa.Column('storage_path',sa.String,nullable=False), sa.Column('is_primary',sa.Boolean,nullable=False,server_default=sa.text('0')), sa.Column('page_count',sa.Integer), sa.Column('thumbnail_path',sa.String), sa.Column('ocr_text',sa.String))
    op.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS doc_search USING fts5(
            document_id UNINDEXED,
            title, document_number, sender, recipient, description, tags, ocr_text,
            tokenize='porter'
        );
    """)

def downgrade():
    op.execute('DROP TABLE IF EXISTS doc_search;')
    op.drop_table('document_files')
    op.drop_table('documents')
