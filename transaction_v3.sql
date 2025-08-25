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
-- Name: deletedtransactions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.deletedtransactions (
    id integer NOT NULL,
    client_id integer NOT NULL,
    transaction_id integer NOT NULL
);


ALTER TABLE public.deletedtransactions OWNER TO postgres;

--
-- Name: deleted_transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.deleted_transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.deleted_transactions_id_seq OWNER TO postgres;

--
-- Name: deleted_transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.deleted_transactions_id_seq OWNED BY public.deletedtransactions.id;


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
-- Name: journal; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.journal (
    id integer NOT NULL,
    client_id integer,
    action character varying(100) NOT NULL,
    details text,
    "time" timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.journal OWNER TO postgres;

--
-- Name: journal_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.journal_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.journal_id_seq OWNER TO postgres;

--
-- Name: journal_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.journal_id_seq OWNED BY public.journal.id;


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
-- Name: deletedtransactions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deletedtransactions ALTER COLUMN id SET DEFAULT nextval('public.deleted_transactions_id_seq'::regclass);


--
-- Name: deposit id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deposit ALTER COLUMN id SET DEFAULT nextval('public.depots_id_seq'::regclass);


--
-- Name: journal id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.journal ALTER COLUMN id SET DEFAULT nextval('public.journal_id_seq'::regclass);


--
-- Name: transactions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions ALTER COLUMN id SET DEFAULT nextval('public.transactions_id_seq'::regclass);


--
-- Data for Name: accounts; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.accounts (id, account_number, client_id, created_at, balance, status, transaction_code) FROM stdin;
6	ACC000005	3	2025-08-20 18:31:41.255663	545000.000	active	1234
10	ACC000009	5	2025-08-22 06:49:10.53947	45000.000	active	1234
4	ACC000003	2	2025-08-19 14:44:03.732968	620999.000	active	1234
12	ACC000011	6	2025-08-23 21:21:10.143295	11000.000	closed	1234
14	ACC000013	5	2025-08-24 18:49:57.320152	65000.000	active	1234
8	ACC000007	4	2025-08-22 06:22:49.592102	50000.000	active	1234
16	ACC000015	1	2025-08-25 14:18:42.628887	10000.000	active	1234
18	ACC000017	6	2025-08-27 22:45:16.741628	10800.000	active	1234
2	ACC000001	1	2025-08-15 16:26:46.620064	209200.000	closed	1234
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
-- Data for Name: deletedtransactions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.deletedtransactions (id, client_id, transaction_id) FROM stdin;
1	4	36
2	4	33
\.


--
-- Data for Name: deposit; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.deposit (id, account_number, amount, date, source) FROM stdin;
\.


--
-- Data for Name: journal; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.journal (id, client_id, action, details, "time") FROM stdin;
1	2	connexion_reussie_sur_ACC000001	IP: 127.0.0.1	2025-08-30 11:12:59.62682
2	2	transaction_echoue:depot vers ACC000001,code_incorect	IP: 127.0.0.1	2025-08-30 11:22:03.181337
3	2	transaction_reussie:transfert de {sender_account_number} vers {receiver_account_number}	IP: 127.0.0.1	2025-08-30 11:27:07.524493
4	2	blocage_du_compte_ACC000001_par_client_id_2	IP: 127.0.0.1	2025-08-30 11:27:16.484909
5	2	deblocage_du_compte_ACC000001 par_client_id2	IP: 127.0.0.1	2025-08-30 11:27:30.147084
6	2	transaction_echoue:retrait_sur_ACC000001,code incorrect	IP: 127.0.0.1	2025-08-30 11:29:00.971285
7	2	transaction_reussie:retrait sur ACC000001	IP: 127.0.0.1	2025-08-30 11:29:13.809621
8	2	transaction_reussie:retrait sur ACC000001	IP: 127.0.0.1	2025-08-30 11:29:13.854735
9	2	transaction_echoue:transfert deACC000001 vers ACC000017, solde_insuffisant	IP: 127.0.0.1	2025-08-30 11:33:42.836744
10	2	transaction_echoue:transfert de ACC000001 vers ACC000017, code_incorrect	IP: 127.0.0.1	2025-08-30 11:37:01.03349
11	2	transaction_reussie:transfert de {sender_account_number} vers {receiver_account_number}	IP: 127.0.0.1	2025-08-30 11:41:41.9697
12	2	blocage_du_compte_ACC000001_par_client_id_2	IP: 127.0.0.1	2025-08-30 11:42:48.135294
13	2	transaction_echoue:transfert de ACC000001 vers ACC000017, compte bloque	IP: 127.0.0.1	2025-08-30 11:43:02.075388
14	2	transaction_echoue:transfert de ACC000001 vers ACC000017, compte bloque	IP: 127.0.0.1	2025-08-30 11:43:02.670018
\.


--
-- Data for Name: transactions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.transactions (id, sender_account_number, receiver_account_number, amount, "time", transaction_type, source) FROM stdin;
1	\N	ACC000003	200000.000	2025-08-20 17:12:43.70893	DEPOSIT	banque
2	\N	ACC000005	500000.000	2025-08-20 18:32:27.247175	DEPOSIT	bank
4	ACC000003	\N	55000.000	2025-08-20 18:46:16.95608	WITHDRAW	bank
5	\N	ACC000003	24000.000	2025-08-20 18:47:13.996648	DEPOSIT	bank
6	\N	ACC000003	100000.000	2025-08-20 18:47:33.75478	DEPOSIT	check
7	ACC000003	ACC000001	150000.000	2025-08-20 18:48:11.239188	TRANSFER	ACC000003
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
33	\N	ACC000007	20000.000	2025-08-28 12:50:41.305122	DEPOSIT	check
34	\N	ACC000007	20000.000	2025-08-28 12:54:06.775174	DEPOSIT	check
35	\N	ACC000007	20000.000	2025-08-28 12:56:05.938056	DEPOSIT	check
36	ACC000007	ACC000015	10000.000	2025-08-28 12:57:04.098036	TRANSFER	ACC000007
37	ACC000001	ACC000017	10000.000	2025-08-30 11:27:07.508156	TRANSFER	ACC000001
38	ACC000001	\N	10000.000	2025-08-30 11:29:13.806554	WITHDRAW	mobile-transfert
39	ACC000001	\N	10000.000	2025-08-30 11:29:13.85206	WITHDRAW	mobile-transfert
40	ACC000001	ACC000017	800.000	2025-08-30 11:41:41.917459	TRANSFER	ACC000001
\.


--
-- Name: account_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.account_id_seq', 18, true);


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
-- Name: deleted_transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.deleted_transactions_id_seq', 2, true);


--
-- Name: depots_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.depots_id_seq', 1, false);


--
-- Name: journal_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.journal_id_seq', 14, true);


--
-- Name: transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.transactions_id_seq', 40, true);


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
-- Name: deletedtransactions deleted_transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deletedtransactions
    ADD CONSTRAINT deleted_transactions_pkey PRIMARY KEY (id);


--
-- Name: deposit depots_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deposit
    ADD CONSTRAINT depots_pkey PRIMARY KEY (id);


--
-- Name: journal journal_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.journal
    ADD CONSTRAINT journal_pkey PRIMARY KEY (id);


--
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (id);


--
-- Name: deletedtransactions unique_client_transaction; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deletedtransactions
    ADD CONSTRAINT unique_client_transaction UNIQUE (client_id, transaction_id);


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
-- Name: deletedtransactions deleted_transactions_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deletedtransactions
    ADD CONSTRAINT deleted_transactions_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id);


--
-- Name: deletedtransactions deleted_transactions_transaction_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.deletedtransactions
    ADD CONSTRAINT deleted_transactions_transaction_id_fkey FOREIGN KEY (transaction_id) REFERENCES public.transactions(id);


--
-- Name: journal journal_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.journal
    ADD CONSTRAINT journal_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id);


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
-- Name: SCHEMA public; Type: ACL; Schema: -; Owner: pg_database_owner
--

GRANT USAGE ON SCHEMA public TO admin_user;
GRANT ALL ON SCHEMA public TO full_access_user;


--
-- Name: TABLE accounts; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT ON TABLE public.accounts TO admin_user;
GRANT ALL ON TABLE public.accounts TO full_access_user;


--
-- Name: TABLE clients; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT ON TABLE public.clients TO admin_user;
GRANT ALL ON TABLE public.clients TO full_access_user;


--
-- Name: TABLE deletedtransactions; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT ON TABLE public.deletedtransactions TO admin_user;
GRANT ALL ON TABLE public.deletedtransactions TO full_access_user;


--
-- Name: TABLE deposit; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT ON TABLE public.deposit TO admin_user;
GRANT ALL ON TABLE public.deposit TO full_access_user;


--
-- Name: TABLE journal; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT ON TABLE public.journal TO admin_user;
GRANT ALL ON TABLE public.journal TO full_access_user;


--
-- Name: TABLE transactions; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT ON TABLE public.transactions TO admin_user;
GRANT ALL ON TABLE public.transactions TO full_access_user;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: public; Owner: postgres
--

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public GRANT SELECT ON TABLES TO admin_user;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public GRANT ALL ON TABLES TO full_access_user;


--
-- PostgreSQL database dump complete
--

