--
-- PostgreSQL database dump
--

\restrict HX4400P2dzLwcdPC9rkMIMjoMvgbkCHfx3eaIlZjIjQMqkMHhCwcZnDsLxExcBN

-- Dumped from database version 17.6
-- Dumped by pg_dump version 17.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: categorias; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.categorias (
    id integer NOT NULL,
    nombre character varying(80) NOT NULL,
    descripcion character varying(500),
    CONSTRAINT ck_categoria_nombre CHECK ((btrim((nombre)::text) <> ''::text))
);


--
-- Name: categorias_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.categorias_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: categorias_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.categorias_id_seq OWNED BY public.categorias.id;


--
-- Name: devoluciones; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.devoluciones (
    id integer NOT NULL,
    prestamo_id integer NOT NULL,
    fecha_devolucion timestamp without time zone NOT NULL,
    condicion_equipo character varying(6) NOT NULL,
    observaciones character varying(500),
    CONSTRAINT ck_devolucion_condicion CHECK (((condicion_equipo)::text = ANY ((ARRAY['BUENO'::character varying, 'DANADO'::character varying])::text[])))
);


--
-- Name: devoluciones_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.devoluciones_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: devoluciones_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.devoluciones_id_seq OWNED BY public.devoluciones.id;


--
-- Name: equipos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.equipos (
    id integer NOT NULL,
    codigo character varying(40) NOT NULL,
    nombre character varying(120) NOT NULL,
    descripcion character varying(500),
    marca character varying(80) NOT NULL,
    modelo character varying(80) NOT NULL,
    categoria_id integer NOT NULL,
    estado character varying(16) NOT NULL,
    fecha_registro timestamp without time zone NOT NULL,
    CONSTRAINT ck_equipo_codigo CHECK ((btrim((codigo)::text) <> ''::text)),
    CONSTRAINT ck_equipo_estado CHECK (((estado)::text = ANY ((ARRAY['DISPONIBLE'::character varying, 'PRESTADO'::character varying, 'MANTENIMIENTO'::character varying])::text[]))),
    CONSTRAINT ck_equipo_nombre CHECK ((btrim((nombre)::text) <> ''::text))
);


--
-- Name: equipos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.equipos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: equipos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.equipos_id_seq OWNED BY public.equipos.id;


--
-- Name: prestamos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.prestamos (
    id integer NOT NULL,
    usuario_id integer NOT NULL,
    equipo_id integer NOT NULL,
    fecha_prestamo timestamp without time zone NOT NULL,
    fecha_devolucion_prevista timestamp without time zone NOT NULL,
    estado character varying(10) NOT NULL,
    observaciones character varying(500),
    CONSTRAINT ck_prestamo_estado CHECK (((estado)::text = ANY ((ARRAY['ACTIVO'::character varying, 'FINALIZADO'::character varying])::text[]))),
    CONSTRAINT ck_prestamo_fechas CHECK ((fecha_devolucion_prevista > fecha_prestamo))
);


--
-- Name: prestamos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.prestamos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: prestamos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.prestamos_id_seq OWNED BY public.prestamos.id;


--
-- Name: usuarios; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.usuarios (
    id integer NOT NULL,
    ci character varying(30) NOT NULL,
    nombres character varying(80) NOT NULL,
    apellidos character varying(80) NOT NULL,
    correo character varying(254) NOT NULL,
    matricula character varying(30),
    tipo_usuario character varying(16) NOT NULL,
    activo boolean NOT NULL,
    fecha_registro timestamp without time zone NOT NULL,
    CONSTRAINT ck_usuario_ci CHECK ((btrim((ci)::text) <> ''::text)),
    CONSTRAINT ck_usuario_tipo CHECK (((tipo_usuario)::text = ANY ((ARRAY['ESTUDIANTE'::character varying, 'DOCENTE'::character varying, 'ADMINISTRATIVO'::character varying])::text[])))
);


--
-- Name: usuarios_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.usuarios_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: usuarios_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.usuarios_id_seq OWNED BY public.usuarios.id;


--
-- Name: categorias id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categorias ALTER COLUMN id SET DEFAULT nextval('public.categorias_id_seq'::regclass);


--
-- Name: devoluciones id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.devoluciones ALTER COLUMN id SET DEFAULT nextval('public.devoluciones_id_seq'::regclass);


--
-- Name: equipos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.equipos ALTER COLUMN id SET DEFAULT nextval('public.equipos_id_seq'::regclass);


--
-- Name: prestamos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prestamos ALTER COLUMN id SET DEFAULT nextval('public.prestamos_id_seq'::regclass);


--
-- Name: usuarios id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios ALTER COLUMN id SET DEFAULT nextval('public.usuarios_id_seq'::regclass);


--
-- Data for Name: categorias; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.categorias (id, nombre, descripcion) FROM stdin;
1	Computación	Computadoras y periféricos para prácticas de informática.
2	Audiovisual	Equipos de proyección y accesorios de video.
3	Electrónica	Instrumentos de medición y placas de desarrollo.
4	Redes	Equipos para prácticas de conectividad.
5	Herramientas	Herramientas para montaje y mantenimiento.
\.


--
-- Data for Name: devoluciones; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.devoluciones (id, prestamo_id, fecha_devolucion, condicion_equipo, observaciones) FROM stdin;
1	2	2026-12-04 10:30:00	BUENO	Entrega completa, con sus accesorios.
2	4	2026-12-08 10:30:00	DANADO	El conector de video requiere revisión.
3	7	2026-12-09 10:30:00	BUENO	Entrega completa, con sus accesorios.
\.


--
-- Data for Name: equipos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.equipos (id, codigo, nombre, descripcion, marca, modelo, categoria_id, estado, fecha_registro) FROM stdin;
6	INF-DEMO-006	Multímetro UNI-T	\N	UNI-T	UT39A	3	DISPONIBLE	2026-10-27 10:30:00
7	INF-DEMO-007	Placa Arduino UNO	\N	Arduino	UNO R3	3	DISPONIBLE	2026-10-27 10:30:00
10	INF-DEMO-010	Cable HDMI de 2 m	\N	UGREEN	HDMI 2.0	2	DISPONIBLE	2026-10-27 10:30:00
11	INF-DEMO-011	Teclado USB	\N	Logitech	K120	1	DISPONIBLE	2026-10-27 10:30:00
12	INF-DEMO-012	Router inalámbrico	\N	TP-Link	Archer C6	4	DISPONIBLE	2026-10-27 10:30:00
13	INF-DEMO-013	Switch de ocho puertos	\N	TP-Link	TL-SG108	4	MANTENIMIENTO	2026-10-27 10:30:00
14	INF-DEMO-014	Estación de soldadura	\N	Weller	WE1010	5	MANTENIMIENTO	2026-10-27 10:30:00
15	INF-DEMO-015	Kit de herramientas electrónicas	\N	iFixit	Essential	5	DISPONIBLE	2026-10-27 10:30:00
1	INF-DEMO-001	Computadora portátil ThinkPad	\N	Lenovo	E14	1	PRESTADO	2026-10-27 10:30:00
2	INF-DEMO-002	Computadora portátil Latitude	\N	Dell	5440	1	DISPONIBLE	2026-10-27 10:30:00
3	INF-DEMO-003	Proyector PowerLite	\N	Epson	X49	2	PRESTADO	2026-10-27 10:30:00
4	INF-DEMO-004	Proyector ViewSonic	\N	ViewSonic	PA503S	2	MANTENIMIENTO	2026-10-27 10:30:00
5	INF-DEMO-005	Multímetro digital Fluke	\N	Fluke	117	3	PRESTADO	2026-10-27 10:30:00
8	INF-DEMO-008	Raspberry Pi 4	\N	Raspberry Pi	4 Model B	3	PRESTADO	2026-10-27 10:30:00
9	INF-DEMO-009	Placa Arduino Mega	\N	Arduino	Mega 2560	3	DISPONIBLE	2026-10-27 10:30:00
\.


--
-- Data for Name: prestamos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.prestamos (id, usuario_id, equipo_id, fecha_prestamo, fecha_devolucion_prevista, estado, observaciones) FROM stdin;
1	1	1	2026-12-06 10:30:00	2026-12-08 10:30:00	ACTIVO	Práctica de laboratorio · Demostración 01
2	2	2	2026-12-03 10:30:00	2026-12-07 10:30:00	FINALIZADO	Práctica de laboratorio · Demostración 02
3	6	3	2026-12-10 10:30:00	2026-12-14 10:30:00	ACTIVO	Práctica de laboratorio · Demostración 03
4	7	4	2026-12-07 10:30:00	2026-12-11 10:30:00	FINALIZADO	Práctica de laboratorio · Demostración 04
5	4	5	2026-12-05 10:30:00	2026-12-08 10:30:00	ACTIVO	Práctica de laboratorio · Demostración 05
6	5	8	2026-12-09 10:30:00	2026-12-14 10:30:00	ACTIVO	Práctica de laboratorio · Demostración 06
7	9	9	2026-12-08 10:30:00	2026-12-12 10:30:00	FINALIZADO	Práctica de laboratorio · Demostración 07
\.


--
-- Data for Name: usuarios; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.usuarios (id, ci, nombres, apellidos, correo, matricula, tipo_usuario, activo, fecha_registro) FROM stdin;
1	DEMO-001	Lucía	Prado Quispe	usuario1@laboratorio.example	MAT-DEMO-001	ESTUDIANTE	t	2026-10-27 10:30:00
2	DEMO-002	Mateo	Salazar Lima	usuario2@laboratorio.example	MAT-DEMO-002	ESTUDIANTE	t	2026-10-27 10:30:00
3	DEMO-003	Valentina	Condori Rojas	usuario3@laboratorio.example	MAT-DEMO-003	ESTUDIANTE	t	2026-10-27 10:30:00
4	DEMO-004	Diego	Vargas Loza	usuario4@laboratorio.example	MAT-DEMO-004	ESTUDIANTE	t	2026-10-27 10:30:00
5	DEMO-005	Mariana	Flores Choque	usuario5@laboratorio.example	MAT-DEMO-005	ESTUDIANTE	t	2026-10-27 10:30:00
6	DEMO-006	Andrés	Mendoza Apaza	usuario6@laboratorio.example	\N	DOCENTE	t	2026-10-27 10:30:00
7	DEMO-007	Gabriela	Miranda Nina	usuario7@laboratorio.example	\N	DOCENTE	t	2026-10-27 10:30:00
8	DEMO-008	Joaquín	Paredes Soliz	usuario8@laboratorio.example	\N	DOCENTE	t	2026-10-27 10:30:00
9	DEMO-009	Camila	Mamani Cruz	usuario9@laboratorio.example	\N	ADMINISTRATIVO	t	2026-10-27 10:30:00
10	DEMO-010	Nicolás	Arias Copa	usuario10@laboratorio.example	\N	ADMINISTRATIVO	f	2026-10-27 10:30:00
\.


--
-- Name: categorias_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.categorias_id_seq', 5, true);


--
-- Name: devoluciones_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.devoluciones_id_seq', 3, true);


--
-- Name: equipos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.equipos_id_seq', 15, true);


--
-- Name: prestamos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.prestamos_id_seq', 7, true);


--
-- Name: usuarios_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.usuarios_id_seq', 10, true);


--
-- Name: categorias categorias_nombre_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categorias
    ADD CONSTRAINT categorias_nombre_key UNIQUE (nombre);


--
-- Name: categorias categorias_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categorias
    ADD CONSTRAINT categorias_pkey PRIMARY KEY (id);


--
-- Name: devoluciones devoluciones_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.devoluciones
    ADD CONSTRAINT devoluciones_pkey PRIMARY KEY (id);


--
-- Name: devoluciones devoluciones_prestamo_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.devoluciones
    ADD CONSTRAINT devoluciones_prestamo_id_key UNIQUE (prestamo_id);


--
-- Name: equipos equipos_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.equipos
    ADD CONSTRAINT equipos_codigo_key UNIQUE (codigo);


--
-- Name: equipos equipos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.equipos
    ADD CONSTRAINT equipos_pkey PRIMARY KEY (id);


--
-- Name: prestamos prestamos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prestamos
    ADD CONSTRAINT prestamos_pkey PRIMARY KEY (id);


--
-- Name: usuarios usuarios_ci_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_ci_key UNIQUE (ci);


--
-- Name: usuarios usuarios_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_pkey PRIMARY KEY (id);


--
-- Name: ix_equipos_categoria_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_equipos_categoria_id ON public.equipos USING btree (categoria_id);


--
-- Name: ix_prestamos_equipo_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_prestamos_equipo_id ON public.prestamos USING btree (equipo_id);


--
-- Name: ix_prestamos_usuario_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_prestamos_usuario_id ON public.prestamos USING btree (usuario_id);


--
-- Name: ux_prestamo_equipo_activo; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ux_prestamo_equipo_activo ON public.prestamos USING btree (equipo_id) WHERE ((estado)::text = 'ACTIVO'::text);


--
-- Name: devoluciones devoluciones_prestamo_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.devoluciones
    ADD CONSTRAINT devoluciones_prestamo_id_fkey FOREIGN KEY (prestamo_id) REFERENCES public.prestamos(id) ON DELETE RESTRICT;


--
-- Name: equipos equipos_categoria_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.equipos
    ADD CONSTRAINT equipos_categoria_id_fkey FOREIGN KEY (categoria_id) REFERENCES public.categorias(id) ON DELETE RESTRICT;


--
-- Name: prestamos prestamos_equipo_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prestamos
    ADD CONSTRAINT prestamos_equipo_id_fkey FOREIGN KEY (equipo_id) REFERENCES public.equipos(id) ON DELETE RESTRICT;


--
-- Name: prestamos prestamos_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prestamos
    ADD CONSTRAINT prestamos_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.usuarios(id) ON DELETE RESTRICT;


--
-- PostgreSQL database dump complete
--

\unrestrict HX4400P2dzLwcdPC9rkMIMjoMvgbkCHfx3eaIlZjIjQMqkMHhCwcZnDsLxExcBN

