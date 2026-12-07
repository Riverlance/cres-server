from typing import Sequence, Union

from alembic import op



revision: str = '20261207_02'
down_revision: Union[str, None] = '20261207_01'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
  op.execute('''
    INSERT INTO resources (
      title,
      description,
      theme,
      media_type,
      age_min,
      age_max,
      link,
      license
    )
    VALUES
      (
        'O clima no nosso bairro',
        'Observe como árvores, calçadas e construções influenciam a temperatura perto de casa.',
        'Clima e energia',
        'Vídeo',
        12,
        15,
        'https://example.org/cres/recursos/clima-no-nosso-bairro',
        'CC BY 4.0'
      ),
      (
        'Energia em movimento',
        'Um jogo para descobrir como diferentes fontes de energia chegam até a comunidade.',
        'Clima e energia',
        'Jogo',
        10,
        14,
        'https://example.org/cres/recursos/energia-em-movimento',
        'CC BY-SA 4.0'
      ),
      (
        'A viagem de uma gota d’água',
        'Acompanhe o caminho da água da nascente até as casas e os rios.',
        'Água e comunidades',
        'Animação',
        10,
        13,
        'https://example.org/cres/recursos/viagem-da-gota',
        'CC BY 4.0'
      ),
      (
        'Quem vive na floresta?',
        'Conheça relações entre plantas, animais e pessoas que protegem a biodiversidade.',
        'Natureza e biodiversidade',
        'Guia',
        12,
        16,
        'https://example.org/cres/recursos/quem-vive-na-floresta',
        'CC BY-NC 4.0'
      ),
      (
        'Missão: cuidar do mangue',
        'Resolva desafios sobre os manguezais e as comunidades que vivem perto deles.',
        'Natureza e biodiversidade',
        'Jogo',
        11,
        15,
        'https://example.org/cres/recursos/cuidar-do-mangue',
        'CC BY-SA 4.0'
      ),
      (
        'Da nascente ao oceano',
        'Uma conversa sobre bacias hidrográficas, uso da água e cuidado coletivo.',
        'Água e comunidades',
        'Podcast',
        14,
        18,
        'https://example.org/cres/recursos/nascente-ao-oceano',
        'CC BY 4.0'
      ),
      (
        'Detetives dos resíduos',
        'Investigue o que é descartado na escola e proponha formas de reduzir o lixo.',
        'Consumo e resíduos',
        'Atividade interativa',
        10,
        14,
        'https://example.org/cres/recursos/detetives-dos-residuos',
        'CC BY 4.0'
      ),
      (
        'A segunda vida dos objetos',
        'Ideias para reparar, compartilhar e reaproveitar objetos do cotidiano.',
        'Consumo e resíduos',
        'Guia',
        12,
        16,
        'https://example.org/cres/recursos/segunda-vida-dos-objetos',
        'Domínio público'
      ),
      (
        'Uma horta em cada escola',
        'Planeje uma horta escolar e aprenda sobre solo, alimentos e trabalho em grupo.',
        'Alimentação sustentável',
        'Sequência didática',
        11,
        15,
        'https://example.org/cres/recursos/horta-em-cada-escola',
        'CC BY-SA 4.0'
      ),
      (
        'Cidade fresca, cidade viva',
        'Uma atividade para pensar em sombra, áreas verdes e espaços públicos mais agradáveis.',
        'Cidades sustentáveis',
        'Infográfico',
        13,
        17,
        'https://example.org/cres/recursos/cidade-fresca',
        'CC BY 4.0'
      ),
      (
        'A trilha do alimento',
        'Siga a jornada dos alimentos e conheça escolhas que valorizam a produção local.',
        'Alimentação sustentável',
        'Atividade interativa',
        12,
        16,
        'https://example.org/cres/recursos/trilha-do-alimento',
        'CC BY-NC 4.0'
      ),
      (
        'Justiça climática em debate',
        'Textos e perguntas para conversar sobre impactos climáticos e desigualdades.',
        'Clima e energia',
        'Texto',
        15,
        18,
        'https://example.org/cres/recursos/justica-climatica',
        'CC BY 4.0'
      )
  ''')



def downgrade() -> None:
  op.execute('''
    DELETE FROM resources
    WHERE link IN (
      'https://example.org/cres/recursos/clima-no-nosso-bairro',
      'https://example.org/cres/recursos/energia-em-movimento',
      'https://example.org/cres/recursos/viagem-da-gota',
      'https://example.org/cres/recursos/quem-vive-na-floresta',
      'https://example.org/cres/recursos/cuidar-do-mangue',
      'https://example.org/cres/recursos/nascente-ao-oceano',
      'https://example.org/cres/recursos/detetives-dos-residuos',
      'https://example.org/cres/recursos/segunda-vida-dos-objetos',
      'https://example.org/cres/recursos/horta-em-cada-escola',
      'https://example.org/cres/recursos/cidade-fresca',
      'https://example.org/cres/recursos/trilha-do-alimento',
      'https://example.org/cres/recursos/justica-climatica'
    )
  ''')
