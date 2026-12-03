CREATE TABLE "attributes" (
	"key" text NOT NULL,
	"value" text NOT NULL,
	"device_uuid" varchar NOT NULL,
	PRIMARY KEY (device_uuid, key)
);
CREATE TABLE "backups" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"limit" integer,
	"project_uuid" varchar NOT NULL,
	"auto" boolean NOT NULL DEFAULT (0),
	"name" varchar NOT NULL,
	"description" varchar,
	"archive" boolean NOT NULL DEFAULT (0),
	"user_uuid" varchar NOT NULL,
	"owner_uuid" varchar NOT NULL,
	"project_name" varchar NOT NULL,
	"createtime" datetime NOT NULL DEFAULT (datetime('now')),
	"path" varchar NOT NULL DEFAULT ('')
);
CREATE TABLE "block_symbol_attributes" (
	"path" varchar PRIMARY KEY NOT NULL,
	"project_uuid" varchar NOT NULL,
	"hash" integer NOT NULL,
	"ticket" integer NOT NULL DEFAULT (1),
	"attr" text NOT NULL
);
CREATE TABLE "boards" (
	"id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
	"project_uuid" varchar (32) NOT NULL,
	"sch_uuid" varchar (32) NOT NULL,
	"name" varchar (255) NOT NULL,
	"sort" INTEGER NOT NULL,
	CONSTRAINT "project" FOREIGN KEY ("project_uuid") REFERENCES "projects" ("uuid")
);
CREATE TABLE "categories" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"name" varchar NOT NULL,
	"type" integer NOT NULL,
	"user_uuid" varchar,
	"parent_uuid" varchar,
	"name_cn" varchar,
	"order_no" REAL,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE "coppers" (
	"path" varchar NOT NULL,
	"project_uuid" varchar NOT NULL,
	"dataStr" varchar NOT NULL,
	"ticket" integer NOT NULL DEFAULT (1),
	PRIMARY KEY ("path", "project_uuid")
);
CREATE TABLE "notifications" (
	"uuid" integer PRIMARY KEY AUTOINCREMENT NOT NULL,
	"user_uuid" varchar NOT NULL,
	"content" varchar NOT NULL,
	"type" varchar NOT NULL,
	"status" varchar NOT NULL,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE "projects" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"archive" boolean NOT NULL,
	"name" varchar NOT NULL,
	"content" varchar NOT NULL,
	"cbb_project" boolean NOT NULL DEFAULT (0),
	"thumb" varchar NOT NULL,
	"ticket" integer NOT NULL,
	"g_ticket" integer NOT NULL DEFAULT (1),
	"owner_uuid" varchar,
	"creator_uuid" varchar,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now')),
	"modifier_uuid" varchar,
	"boards" varchar NOT NULL DEFAULT ('{}'),
	"block_symbol_attrs_groups" varchar NOT NULL DEFAULT ('{}'),
	"pcb_count" integer NOT NULL DEFAULT (0)
, default_sheet TEXT DEFAULT "");
CREATE TABLE "project_logs" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"project_uuid" varchar NOT NULL,
	"content" varchar NOT NULL,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE "project_members" (
	"role" integer NOT NULL,
	"project_uuid" varchar NOT NULL,
	"user_uuid" varchar NOT NULL,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now')),
	PRIMARY KEY ("project_uuid", "user_uuid")
);
CREATE TABLE "schematics" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"description" varchar NOT NULL DEFAULT (''),
	"ticket" integer NOT NULL DEFAULT (1),
	"sheet_count" integer NOT NULL DEFAULT (0),
	"project_uuid" varchar NOT NULL,
	"name" varchar NOT NULL,
	"display_name" varchar NOT NULL,
	"createtime" integer NOT NULL,
	"updatetime" integer NOT NULL,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now')),
	"sort" varchar NOT NULL DEFAULT ('')
);
CREATE TABLE "sessions" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"key" varchar NOT NULL,
	"value" text NOT NULL
);
CREATE TABLE "system_attributes" (
	"property" varchar (255) PRIMARY KEY NOT NULL,
	"type" varchar (255) NOT NULL,
	"object" varchar (255) NOT NULL,
	"show_status" varchar
);
CREATE TABLE "team_members" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"role" integer NOT NULL,
	"team_uuid" varchar,
	"user_uuid" varchar,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE "users" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"username" varchar NOT NULL,
	"nickname" varchar NOT NULL,
	"password" varchar (255),
	"preference" varchar,
	"avatar" varchar,
	"team" boolean NOT NULL DEFAULT (0),
	CONSTRAINT "UQ_4baf95322bd69fe419c26c5430c" UNIQUE ("username")
);
CREATE TABLE "system_config" (
	"key" varchar PRIMARY KEY NOT NULL,
	"value" varchar NOT NULL
);
CREATE TABLE "db_paths" (
	"path"  varchar NOT NULL PRIMARY KEY,
	"name"  varchar NOT NULL,
	"version"  varchar NOT NULL,
	"system"  boolean NOT NULL,
	"type"  INTEGER NOT NULL,
	"last_open_time" datetime NOT NULL
);
CREATE TABLE "db_versions" (
	"key" varchar PRIMARY KEY NOT NULL,
	"value" varchar NOT NULL
);
CREATE TABLE "resources" (
	"hash" varchar PRIMARY KEY NOT NULL,
	"dataStr" varchar NOT NULL,
	"filename" varchar,
	"owner_uuid" varchar,
	"ticket" integer NOT NULL DEFAULT (1)
);
CREATE TABLE "texts" (
	"path" varchar NOT NULL,
	"project_uuid" varchar NOT NULL,
	"dataStr" varchar NOT NULL,
	"ticket" integer NOT NULL DEFAULT (1),
	PRIMARY KEY ("path", "project_uuid")
);
CREATE TABLE "editor_caches" (
	"key" varchar NOT NULL,
	"value" TEXT NOT NULL,
	PRIMARY KEY ("key")
);
CREATE TABLE "broadcast_messages" (
	"id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
	"key" varchar NOT NULL,
	"value" varchar NOT NULL,
	"created_at" REAL NOT NULL
);
CREATE TABLE "components" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"title" varchar NOT NULL,
	"display_title" varchar NOT NULL,
	"description" varchar NOT NULL,
	"source" varchar,
	"version" varchar,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now')),
	"ticket" integer NOT NULL,
	"docType" integer NOT NULL,
	"dataStr" text NOT NULL,
	"createTime" datetime NOT NULL DEFAULT (datetime('now')),
	"updateTime" datetime NOT NULL DEFAULT (datetime('now')),
	"modifier_uuid" varchar,
	"creator_uuid" varchar,
	"owner_uuid" varchar,
	"project_uuid" varchar,
	"child_tag" varchar NOT NULL DEFAULT (''),
	"parent_tag" varchar NOT NULL DEFAULT (''),
	'custom_tags' varchar DEFAULT ('')
);
CREATE TABLE "devices" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"description" varchar NOT NULL,
	"title" varchar NOT NULL,
	"display_title" varchar NOT NULL,
	"images" text NOT NULL DEFAULT (''),
	"source" varchar,
	"version" varchar,
	"ticket" integer NOT NULL,
	"footprint_type" integer,
	"symbol_type" integer,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now')),
	"createTime" datetime NOT NULL DEFAULT (datetime('now')),
	"updateTime" datetime NOT NULL DEFAULT (datetime('now')),
	"modifier_uuid" varchar,
	"creator_uuid" varchar,
	"owner_uuid" varchar,
	"project_uuid" varchar NOT NULL,
	"child_tag" varchar NOT NULL DEFAULT (''),
	"parent_tag" varchar NOT NULL DEFAULT (''),
	'custom_tags' varchar DEFAULT ('')
);
CREATE TABLE "components_tmp" (
	"uuid" varchar PRIMARY KEY NOT NULL,
	"title" varchar NOT NULL,
	"display_title" varchar NOT NULL,
	"description" varchar NOT NULL,
	"source" varchar,
	"version" varchar,
	"created_at" datetime NOT NULL DEFAULT (datetime('now')),
	"updated_at" datetime NOT NULL DEFAULT (datetime('now')),
	"ticket" integer NOT NULL,
	"docType" integer NOT NULL,
	"dataStr" text NOT NULL,
	"createTime" datetime NOT NULL DEFAULT (datetime('now')),
	"updateTime" datetime NOT NULL DEFAULT (datetime('now')),
	"modifier_uuid" varchar,
	"creator_uuid" varchar,
	"owner_uuid" varchar,
	"project_uuid" varchar,
	"child_tag" varchar NOT NULL DEFAULT (''),
	"parent_tag" varchar NOT NULL DEFAULT (''),
	'custom_tags' varchar DEFAULT ('')
);
CREATE TABLE "documents" (
    "uuid" varchar PRIMARY KEY NOT NULL,
    "title" varchar NOT NULL,
    "display_title" varchar NOT NULL,
    "description" varchar NOT NULL,
    "docType" integer NOT NULL,
    "dataStr" text NOT NULL,
    "sheet_id" integer NOT NULL DEFAULT (1),
    "ticket" integer NOT NULL DEFAULT (1),
    "sort_ticket" integer NOT NULL DEFAULT (0),
    "created_at" datetime NOT NULL DEFAULT (datetime('now')),
    "updated_at" datetime NOT NULL DEFAULT (datetime('now')),
    "creator_uuid" varchar,
    "schematic_uuid" varchar,
    "project_uuid" varchar,
    "image" text,
    "parent_uuid" varchar
    );
