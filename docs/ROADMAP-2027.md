# Manager School 2.0 — proposta para 2027

**Status:** proposta de reformulação pendente de validação por Miguel. A versão original permanece no histórico e esta revisão não substitui a interface.

## Propósito
Transformar o protótipo acadêmico criado na Fábrica de Programadores em um estudo de caso de engenharia de software e análise educacional. O produto de portfólio será demonstrativo, sem uso com dados reais de estudantes.

## Entregas propostas
| Etapa | Entrega | Critério de aceitação |
|---|---|---|
| 0 | Segurança básica do protótipo | Acesso privado fechado por padrão, CSRF, expiração, cabeçalhos e testes |
| 1 | Descoberta e UX | Mapear fluxos de coordenação/professor, prototipar navegação responsiva e validar o escopo |
| 2 | Arquitetura e modelo | Separar domínio, serviços e persistência; evoluir modelo relacional; documentar migrações e regras de notas |
| 3 | Identidade e acesso | Contas individuais, permissões por perfil, auditoria e limites de tentativas; testes de autorização |
| 4 | Dados e BI | Dashboard por turma, disciplina e período; indicadores documentados, testes de cálculos e de filtros |
| 5 | Demo pública | Base totalmente sintética, separada, sem dados reais nem segredos privados; somente leitura |
| 6 | Qualidade | Testes de integração, acessibilidade e desempenho; CI; documentação de implantação, backup e limitações |

## Decisões que ainda precisam ser tomadas
- Manter Flask/Jinja ou migrar para outra interface somente se houver ganho demonstrável.
- Escolher banco de produção após avaliar requisitos; SQLite continua útil para exercício local, PostgreSQL é uma opção para a versão futura.
- Definir indicadores e regras de avaliação com fatos verificáveis, sem presumir políticas escolares.
- Definir papéis, permissões e retenção de dados. Não usar documentos, nomes, notas ou identificadores reais de alunos nesta demonstração.

## Portfólio
A publicação deve explicar problema, escopo, arquitetura, decisões, testes, dados sintéticos, limites e créditos ao curso e ao apoio de ferramentas. A branch `portfolio-demo` existente tem configuração própria e necessita revisão independente antes de publicação da versão 2.0.
