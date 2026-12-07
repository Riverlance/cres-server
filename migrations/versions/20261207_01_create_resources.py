from typing import Sequence, Union

from alembic import op



revision: str = '20261207_01'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
  op.execute('''
    CREATE TABLE resources (
      id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      title TEXT NOT NULL,
      description TEXT NOT NULL,
      theme TEXT NOT NULL,
      media_type TEXT NOT NULL,
      age_min INTEGER NOT NULL,
      age_max INTEGER NOT NULL,
      link TEXT NOT NULL,
      license TEXT NOT NULL,
      CONSTRAINT ck_resources_age_range CHECK (age_min <= age_max)
    )
  ''')



def downgrade() -> None:
  op.execute('DROP TABLE resources')
