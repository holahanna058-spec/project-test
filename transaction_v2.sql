--
-- PostgreSQL database dump
--

-- Dumped from database version 17.5
-- Dumped by pg_dump version 17.5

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

--
-- Name: create_account(); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.create_account() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
DECLARE
    new_account_number VARCHAR(9);
BEGIN
    -- G‚n‚rer un num‚ro de compte unique (exemple)
    new_account_number := 'ACC' || LPAD(nextval('account_id_seq')::text, 6, '0');

    -- Ins‚rer la ligne dans la table 'accounts' avec un code de transaction par d‚faut
    INSERT INTO accounts (account_number, client_id, created_at, balance, status, transaction_code)
    VALUES (new_account_number, NEW.id, NOW(), 0.000, 'active', 0000);

    RETURN NEW;
END;
$$;


ALTER FUNCTION public.create_account() OWNER TO postgres;

--
-- Name: generate_accountnumber(); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.generate_accountnumber() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
NEW.account_number:='ACC' || TO_CHAR(nextval('account_seq'), 'FM000000');
RETURN NEW;
END;
$$;


ALTER FUNCTION public.generate_accountnumber() OWNER TO postgres;

--
-- Name: generate_cnib(); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.generate_cnib() RETURNS trigger
    LANGUAGE plpgsql
    AS $$ 
BEGIN
NEW.cnib:= 'B' || TO_CHAR(nextval('cnib_seq'), 'FM00000000');
RETURN NEW;
END;
$$;


ALTER FUNCTION public.generate_cnib() OWNER TO postgres;

--
-- Name: manual_create_account(integer, integer); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.manual_create_account(p_client_id integer, p_transaction_code integer DEFAULT 0) RETURNS character varying
    LANGUAGE plpgsql
    AS $$
DECLARE
    new_account_number VARCHAR(9);
BEGIN
    new_account_number := 'ACC' || LPAD(nextval('account_id_seq')::text, 6, '0');

   
    INSERT INTO accounts (
        account_number,
        client_id,
        created_at,
        balance,
        status,
        transaction_code
    )
    VALUES (
        new_account_number,
        p_client_id,
        NOW(),
        0.000,
        'active',
        p_transaction_code
    );

  
    RETURN new_account_number;
END;
$$;


ALTER FUNCTION public.manual_create_account(p_client_id integer, p_transaction_code integer) OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: accounts; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.accounts (
    id bigint NOT NULL,
    account_number character varying(9) NOT NULL,
    client_id bigint NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    balance numeric(12,3) DEFAULT 0.000 NOT NULL,
    status character varying(6) DEFAULT 'active'::character varying NOT NULL,
    transaction_code numeric(4,0) NOT NULL
);


ALTER TABLE public.accounts OWNER TO postgres;

--
-- Name: account_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.account_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.account_id_seq OWNER TO postgres;

--
-- Name: account_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.account_id_seq OWNED BY public.accounts.id;


--
-- Name: account_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.account_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.account_seq OWNER TO postgres;

--
-- Name: clients; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clients (
    id bigint NOT NULL,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    email character varying(100) NOT NULL,
    gender character varying(7) NOT NULL,
    birthdate date NOT NULL,
    cnib character varying(9) NOT NULL,
    password character varying(100) NOT NULL,
    income_source character varying(20) NOT NULL
);


ALTER TABLE public.clients OWNER TO postgres;

--
-- Name: clients_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.clients_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.clients_id_seq OWNER TO postgres;

--
-- Name: clients_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.clients_id_seq OWNED BY public.clients.id;


--
-- Name: cnib_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.cnib_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.cnib_seq OWNER TO postgres;

--
-- Name: deposit; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.deposit (
    id bigint NOT NULL,
    account_number character varying,
    amount numeric(12,3) NOT NULL,
    date timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    source text DEFAULT 'depot'::text,
    CONSTRAINT depots_source_check CHECK ((source = 'depot'::text))
);


ALTER TABLE public.deposit OWNER TO postgres;

--
-- Name: depots_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.depots_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.depots_id_seq OWNER TO postgres;

--
-- Name: depots_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.depots_id_seq OWNED BY public.deposit.id;


--
-- Name: transactions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.transactions (
    id integer NOT NULL,
    sender_account_number character varying(9),
    receiver_account_number character varying(9),
    amount numeric(12,3) NOT NULL,
    "time" timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    transaction_type character varying(20) NOT NULL,
    source character varying(20)
);


ALTER TABLE public.transactions OWNER TO postgres;

--
-- Name: transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.transactions_id_seq OWNER TO postgres;

--
-- Name: transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.transactions_id_seq OWNED BY public.transactions.id;


--
-- Name: accounts id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts ALTER COLUMN id SET DEFAULT nextval('public.account_id_seq'::regclass);


--
-- Name: clients id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clients ALTER COLUMN id SET DEFAULT nextval('public.clients_id_seq'::regclass);


--
-- Name: deposit id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deposit ALTER COLUMN id SET DEFAULT nextval('public.depots_id_seq'::regclass);


--
-- Name: transactions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions ALTER COLUMN id SET DEFAULT nextval('public.transactions_id_seq'::regclass);


--
-- Data for Name: accounts; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.accounts (id, account_number, client_id, created_at, balance, status, transaction_code) FROM stdin;
6	ACC000005	3	2025-08-20 18:31:41.255663	545000.000	active	1234
2	ACC000001	1	2025-08-15 16:26:46.620064	240000.000	active	0
8	ACC000007	4	2025-08-22 06:22:49.592102	0.000	active	1234
10	ACC000009	5	2025-08-22 06:49:10.53947	45000.000	active	1234
4	ACC000003	2	2025-08-19 14:44:03.732968	620999.000	active	1234
12	ACC000011	6	2025-08-23 21:21:10.143295	11000.000	closed	1234
16	ACC000015	1	2025-08-25 14:18:42.628887	0.000	active	1234
14	ACC000013	5	2025-08-24 18:49:57.320152	65000.000	active	1234
\.


--
-- Data for Name: clients; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clients (id, first_name, last_name, email, gender, birthdate, cnib, password, income_source) FROM stdin;
1	Joseph	Kanazoe	joseph.k@email.com	male	1990-05-15	B55543838	mon-mot-de-passe	independant
2	Caroline	Prestance	caro@gmail.com	female	2025-08-02	B67686963	francais	employee
3	Clémentine	Printemps	clementine@gmail.com	female	2025-08-03	B12123444	francais	employee
4	nailah	princesse	nail@gmail.com	female	2025-08-03	B54535255	francais	employee
5	samuel	monsieur	nail@gmail.com	male	2025-08-03	B54535259	francais	employee
6	karl	Dembélé	laura@gmail.com	M	1998-07-15	B00876543	francais	business
\.


--
-- Data for Name: deposit; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.deposit (id, account_number, amount, date, source) FROM stdin;
\.


--
-- Data for Name: transactions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.transactions (id, sender_account_number, receiver_account_number, amount, "time", transaction_type, source) FROM stdin;
1	\N	ACC000003	200000.000	2025-08-20 17:12:43.70893	DEPOSIT	banque
2	\N	ACC000005	500000.000	2025-08-20 18:32:27.247175	DEPOSIT	bank
3	ACC000003	ACC000005	45000.000	2025-08-20 18:45:35.488441	TRANSFER	ACC000003
4	ACC000003	\N	55000.000	2025-08-20 18:46:16.95608	WITHDRAW	bank
5	\N	ACC000003	24000.000	2025-08-20 18:47:13.996648	DEPOSIT	bank
6	\N	ACC000003	100000.000	2025-08-20 18:47:33.75478	DEPOSIT	check
7	ACC000003	ACC000001	150000.000	2025-08-20 18:48:11.239188	TRANSFER	ACC000003
8	\N	ACC000003	2999.000	2025-08-21 22:54:24.362221	DEPOSIT	bank
9	ACC000003	ACC000001	20000.000	2025-08-21 22:54:58.421802	TRANSFER	ACC000003
10	\N	ACC000003	40000.000	2025-08-21 22:55:25.534731	DEPOSIT	bank
11	\N	ACC000003	10000.000	2025-08-21 22:55:57.656818	DEPOSIT	bank
12	\N	ACC000003	300000.000	2025-08-22 01:32:09.062749	DEPOSIT	bank
13	ACC000003	\N	400000.000	2025-08-22 01:32:28.956403	WITHDRAW	bank
14	\N	ACC000003	500000.000	2025-08-22 01:33:31.023703	DEPOSIT	bank
15	\N	ACC000003	60000.000	2025-08-22 01:33:49.488591	DEPOSIT	bank
16	ACC000003	ACC000001	50000.000	2025-08-22 01:36:02.625823	TRANSFER	ACC000003
17	ACC000003	ACC000001	20000.000	2025-08-22 01:36:17.94364	TRANSFER	ACC000003
18	\N	ACC000003	70000.000	2025-08-22 01:38:59.161825	DEPOSIT	species
19	\N	ACC000003	48000.000	2025-08-22 01:39:16.015199	DEPOSIT	bank
20	\N	ACC000003	18000.000	2025-08-22 01:39:55.275103	DEPOSIT	mobile-transfert
21	ACC000003	\N	40000.000	2025-08-22 01:40:19.410229	WITHDRAW	species
22	\N	ACC000003	23000.000	2025-08-22 01:47:43.093143	DEPOSIT	bank
23	\N	ACC000009	45000.000	2025-08-22 06:50:42.03085	DEPOSIT	bank
24	\N	ACC000011	26000.000	2025-08-24 14:07:52.820655	DEPOSIT	bank
25	ACC000011	\N	10000.000	2025-08-24 14:09:16.482957	WITHDRAW	species
26	ACC000011	ACC000003	5000.000	2025-08-24 14:09:54.020593	TRANSFER	ACC000011
27	\N	ACC000013	40000.000	2025-08-25 18:59:46.94373	DEPOSIT	bank
28	\N	ACC000013	5000.000	2025-08-25 19:00:34.74851	DEPOSIT	bank
29	\N	ACC000013	5000.000	2025-08-25 19:00:38.072321	DEPOSIT	bank
30	\N	ACC000013	5000.000	2025-08-25 19:00:40.815425	DEPOSIT	bank
31	\N	ACC000013	5000.000	2025-08-25 19:00:43.283676	DEPOSIT	bank
32	\N	ACC000013	5000.000	2025-08-25 19:00:45.390575	DEPOSIT	bank
\.


--
-- Name: account_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.account_id_seq', 16, true);


--
-- Name: account_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.account_seq', 1, false);


--
-- Name: clients_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.clients_id_seq', 8, true);


--
-- Name: cnib_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.cnib_seq', 2, true);


--
-- Name: depots_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.depots_id_seq', 1, false);


--
-- Name: transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.transactions_id_seq', 32, true);


--
-- Name: accounts account_account_number_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT account_account_number_key UNIQUE (account_number);


--
-- Name: accounts account_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT account_pkey PRIMARY KEY (id);


--
-- Name: clients clients_cnib_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clients
    ADD CONSTRAINT clients_cnib_key UNIQUE (cnib);


--
-- Name: clients clients_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clients
    ADD CONSTRAINT clients_pkey PRIMARY KEY (id);


--
-- Name: deposit depots_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deposit
    ADD CONSTRAINT depots_pkey PRIMARY KEY (id);


--
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (id);


--
-- Name: clients create_account_trigger; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER create_account_trigger AFTER INSERT ON public.clients FOR EACH ROW EXECUTE FUNCTION public.create_account();


--
-- Name: accounts client_fk; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT client_fk FOREIGN KEY (client_id) REFERENCES public.clients(id);


--
-- Name: transactions transactions_receiver_account_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_receiver_account_fkey FOREIGN KEY (receiver_account_number) REFERENCES public.accounts(account_number);


--
-- Name: transactions transactions_sender_account_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_sender_account_fkey FOREIGN KEY (sender_account_number) REFERENCES public.accounts(account_number);


--
-- PostgreSQL database dump complete
--

