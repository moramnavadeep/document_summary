// DocMind Knowledge Graph Schema & Constraints (Neo4j Cypher)

// 1. Uniqueness Constraints
CREATE CONSTRAINT doc_id_unique IF NOT EXISTS
FOR (d:Document) REQUIRE d.id IS UNIQUE;

CREATE CONSTRAINT section_id_unique IF NOT EXISTS
FOR (s:Section) REQUIRE s.id IS UNIQUE;

CREATE CONSTRAINT page_id_unique IF NOT EXISTS
FOR (p:Page) REQUIRE p.id IS UNIQUE;

CREATE CONSTRAINT entity_id_unique IF NOT EXISTS
FOR (e:Entity) REQUIRE e.id IS UNIQUE;

CREATE CONSTRAINT citation_id_unique IF NOT EXISTS
FOR (c:Citation) REQUIRE c.id IS UNIQUE;

CREATE CONSTRAINT author_id_unique IF NOT EXISTS
FOR (a:Author) REQUIRE a.id IS UNIQUE;

// 2. Performance Indexes
CREATE INDEX doc_workspace_idx IF NOT EXISTS
FOR (d:Document) ON (d.workspace_id);

CREATE INDEX entity_name_idx IF NOT EXISTS
FOR (e:Entity) ON (e.name);

CREATE INDEX entity_type_idx IF NOT EXISTS
FOR (e:Entity) ON (e.type);

CREATE INDEX citation_doi_idx IF NOT EXISTS
FOR (c:Citation) ON (c.doi);

CREATE INDEX page_number_idx IF NOT EXISTS
FOR (p:Page) ON (p.page_number);

// 3. Schema Documentation / Relationships:
// (Document)-[:CONTAINS_SECTION]->(Section)
// (Section)-[:CONTAINS_PAGE]->(Page)
// (Page)-[:CONTAINS_PARAGRAPH]->(Paragraph)
// (Paragraph)-[:MENTIONS]->(Entity)
// (Entity)-[:RELATION {type: '...', confidence: 0.95}]->(Entity)
// (Document)-[:CITES]->(Citation)
// (Citation)-[:AUTHORED_BY]->(Author)
// (Document)-[:AUTHORED_BY]->(Author)
