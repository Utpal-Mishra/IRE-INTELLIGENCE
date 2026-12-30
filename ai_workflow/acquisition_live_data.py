"""Selected public CRO CKAN API rows acquired on 2026-12-30; no raw personal data.
Only selected corporate names, exact filing metadata and register fields retained.
"""
import json

CRO_EXTRACT = json.loads(r'''{
  "accessed": "2026-12-30",
  "queries": [
    {
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20%22_id%22%2Cfile_name%2Ccompany_num%2Ccompany_name%2Csubmission_num%2Csubmission_rec_date%2Csubmission_eff_date%2Csubmissions_accounts_to_date%20FROM%20%224dc79788-845b-4373-aaf9-77be6feb049b%22%20WHERE%20company_name%20ILIKE%20'%25ERICSSON%25'%20OR%20company_name%20ILIKE%20'%25PAYPAL%25'%20OR%20company_name%20ILIKE%20'%25QUALCOMM%25'%20OR%20company_name%20ILIKE%20'%25INFINEON%25'%20OR%20company_name%20ILIKE%20'%25OPENTEXT%25'%20OR%20company_name%20ILIKE%20'%25ASTELLAS%25'%20OR%20company_name%20ILIKE%20'%25NOVO%20NORDISK%25'%20OR%20company_name%20ILIKE%20'%25FREUDENBERG%25'%20OR%20company_name%20ILIKE%20'IBM%20%25'%20OR%20company_name%20ILIKE%20'%25DATAVANT%25'%20OR%20company_name%20ILIKE%20'%25DEDALUS%25'%20OR%20company_name%20ILIKE%20'%25STRIPE%25'%20ORDER%20BY%20company_name%2C%20submission_num%20LIMIT%2080",
      "total_returned": 39,
      "id": "filing-1"
    },
    {
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20%22_id%22%2Cfile_name%2Ccompany_num%2Ccompany_name%2Csubmission_num%2Csubmission_rec_date%2Csubmission_eff_date%2Csubmissions_accounts_to_date%20FROM%20%224dc79788-845b-4373-aaf9-77be6feb049b%22%20WHERE%20company_name%20ILIKE%20'%25ANTHROPIC%25'%20OR%20company_name%20ILIKE%20'%25OPENAI%25'%20OR%20company_name%20ILIKE%20'%25EQUAL1%25'%20OR%20company_name%20ILIKE%20'%25MANNA%25'%20OR%20company_name%20ILIKE%20'%25DOTERRA%25'%20OR%20company_name%20ILIKE%20'%25MGS%25'%20OR%20company_name%20ILIKE%20'%25GE%20HEALTHCARE%25'%20OR%20company_name%20ILIKE%20'%25GE%20HEALTH%20CARE%25'%20OR%20company_name%20ILIKE%20'%25HEALTHCARE%20IRELAND%25'%20OR%20company_name%20ILIKE%20'%25HEXiS%25'%20OR%20company_name%20ILIKE%20'%25SONY%20INTERACTIVE%25'%20OR%20company_name%20ILIKE%20'%25OPEN%20TEXT%25'%20OR%20company_name%20ILIKE%20'%25LEVELS%25'%20OR%20company_name%20ILIKE%20'%25QUALCOMM%25'%20OR%20company_name%20ILIKE%20'%25DATAVANT%25'%20ORDER%20BY%20company_name%2C%20submission_num%20LIMIT%20100",
      "total_returned": 57,
      "id": "filing-2"
    },
    {
      "id": "filing-3",
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20%22_id%22%2Cfile_name%2Ccompany_num%2Ccompany_name%2Csubmission_num%2Csubmission_rec_date%2Csubmission_eff_date%2Csubmissions_accounts_to_date%20FROM%20%224dc79788-845b-4373-aaf9-77be6feb049b%22%20WHERE%20company_num%20IN%20('527068'%2C'647967'%2C'660578'%2C'774342'%2C'776612')%20ORDER%20BY%20company_num%20LIMIT%2020",
      "total_returned": 2
    },
    {
      "id": "filing-4",
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20%22_id%22%2Cfile_name%2Ccompany_num%2Ccompany_name%2Csubmission_num%2Csubmission_rec_date%2Csubmission_eff_date%2Csubmissions_accounts_to_date%20FROM%20%224dc79788-845b-4373-aaf9-77be6feb049b%22%20WHERE%20company_num%20IN%20('637935'%2C'698194')%20ORDER%20BY%20company_num%20LIMIT%2020",
      "total_returned": 2
    },
    {
      "id": "registry-1",
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20company_num%2Ccompany_name%2Ccompany_status%2Ccompany_type%2Ccompany_name_eff_date%2Clast_accounts_date%20FROM%20%223fef41bc-b8f4-4b10-8434-ce51c29b1bba%22%20WHERE%20company_num%20IN%20(111917%2C397235%2C684880%2C624989%2C274913%2C582634%2C580201%2C592230%2C753662%2C175102%2C662127%2C16226%2C92815%2C633514%2C603646%2C323825%2C509660%2C21679%2C61378%2C737423%2C422164%2C646492%2C746566%2C513174%2C550927%2C564555%2C599050%2C760497%2C636906%2C478664%2C166586%2C594944%2C683776%2C494068%2C737350%2C228481%2C316633)%20ORDER%20BY%20company_num%20LIMIT%20100",
      "total_returned": 37
    },
    {
      "id": "registry-2",
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20company_num%2Ccompany_name%2Ccompany_status%2Ccompany_type%2Ccompany_name_eff_date%2Clast_accounts_date%20FROM%20%223fef41bc-b8f4-4b10-8434-ce51c29b1bba%22%20WHERE%20company_name%20ILIKE%20'%25DATAVANT%25'%20OR%20company_name%20ILIKE%20'%25EQUAL1%25'%20OR%20company_num%3D774342%20OR%20company_name%20ILIKE%20'%25QT%20TECHNOLOGIES%20IRELAND%25'%20OR%20company_name%20ILIKE%20'%25NEOTOPE%20NEUROSCIENCE%25'%20OR%20company_name%20ILIKE%20'MANNA%20DRONE%25'%20ORDER%20BY%20company_num%20LIMIT%2030",
      "total_returned": 7
    },
    {
      "id": "registry-3",
      "url": "https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20company_num%2Ccompany_name%2Ccompany_status%2Ccompany_type%2Ccompany_name_eff_date%2Clast_accounts_date%20FROM%20%223fef41bc-b8f4-4b10-8434-ce51c29b1bba%22%20WHERE%20company_name%20ILIKE%20'EQUAL%201%20LABORATORIES%25'%20OR%20company_name%20ILIKE%20'LEVELS%20REVENUE%25'%20OR%20company_name%20ILIKE%20'LEVELS%20HOTEL%25'%20ORDER%20BY%20company_num%20LIMIT%2020",
      "total_returned": 2
    }
  ],
  "filings": [
    {
      "_id": 33401,
      "file_name": "130023652.pdf",
      "company_num": "111917",
      "company_name": "ASTELLAS IRELAND CO., LIMITED",
      "submission_num": "SR4474826",
      "submission_rec_date": "2025-01-08T00:00:00",
      "submission_eff_date": "2024-12-31T00:00:00",
      "submissions_accounts_to_date": "2024-03-31T00:00:00",
      "client_id": "astellas-ireland",
      "query_batch": "filing-1"
    },
    {
      "_id": 215232,
      "file_name": "131254225.pdf",
      "company_num": "397235",
      "company_name": "ASTELLAS PHARMA CO. LIMITED",
      "submission_num": "SR4229475",
      "submission_rec_date": "2024-12-13T00:00:00",
      "submission_eff_date": "2024-12-10T00:00:00",
      "submissions_accounts_to_date": "2024-03-31T00:00:00",
      "client_id": "astellas-ireland",
      "query_batch": "filing-1"
    },
    {
      "_id": 190164,
      "file_name": "131848956.pdf",
      "company_num": "684880",
      "company_name": "DEDALUS HEALTHCARE IRELAND LIMITED",
      "submission_num": "SR6787005",
      "submission_rec_date": "2025-09-23T00:00:00",
      "submission_eff_date": "2025-09-23T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "dedalus",
      "query_batch": "filing-1"
    },
    {
      "_id": 194819,
      "file_name": "132319469.pdf",
      "company_num": "624989",
      "company_name": "ERICSSON SOFTWARE TECHNOLOGY IRELAND LIMITED",
      "submission_num": "SR7146970",
      "submission_rec_date": "2025-11-20T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ericsson",
      "query_batch": "filing-1"
    },
    {
      "_id": 163857,
      "file_name": "131447912.pdf",
      "company_num": "274913",
      "company_name": "Freudenberg Medical Ireland LIMITED",
      "submission_num": "SR6154094",
      "submission_rec_date": "2025-08-12T00:00:00",
      "submission_eff_date": "2025-08-03T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "freudenberg-medical",
      "query_batch": "filing-1"
    },
    {
      "_id": 199934,
      "file_name": "132354638.pdf",
      "company_num": "582634",
      "company_name": "IBM GF INTERNATIONAL TREASURY COMPANY DESIGNATED ACTIVITY COMPANY",
      "submission_num": "SR7163159",
      "submission_rec_date": "2025-11-25T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 199999,
      "file_name": "132355346.pdf",
      "company_num": "580201",
      "company_name": "IBM GLOBAL FINANCING IRELAND LIMITED",
      "submission_num": "SR7163115",
      "submission_rec_date": "2025-11-25T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196961,
      "file_name": "132354335.pdf",
      "company_num": "592230",
      "company_name": "IBM GLOBAL SERVICES LIMITED",
      "submission_num": "SR7169342",
      "submission_rec_date": "2025-11-25T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196669,
      "file_name": "132348524.pdf",
      "company_num": "753662",
      "company_name": "IBM INTERNATIONAL INVESTMENTS I UNLIMITED COMPANY",
      "submission_num": "SR7148137",
      "submission_rec_date": "2025-11-24T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 85908,
      "file_name": "132509980.pdf",
      "company_num": "175102",
      "company_name": "IBM INTERNATIONAL TREASURY SERVICES UNLIMITED COMPANY",
      "submission_num": "SR7166751",
      "submission_rec_date": "2025-11-25T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196665,
      "file_name": "132348442.pdf",
      "company_num": "662127",
      "company_name": "IBM INVESTMENTS LIMITED",
      "submission_num": "SR7148199",
      "submission_rec_date": "2025-11-24T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196654,
      "file_name": "132348295.pdf",
      "company_num": "16226",
      "company_name": "IBM IRELAND LIMITED",
      "submission_num": "SR7159079",
      "submission_rec_date": "2025-11-24T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196635,
      "file_name": "132348097.pdf",
      "company_num": "92815",
      "company_name": "IBM IRELAND PRODUCT DISTRIBUTION LIMITED",
      "submission_num": "SR7159110",
      "submission_rec_date": "2025-11-24T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196457,
      "file_name": "132346001.pdf",
      "company_num": "633514",
      "company_name": "IBM PDL INVESTMENTS III LIMITED",
      "submission_num": "SR7159145",
      "submission_rec_date": "2025-11-24T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 196452,
      "file_name": "132345951.pdf",
      "company_num": "603646",
      "company_name": "IBM RETIREMENT FUNDS SERVICES COMPANY LIMITED",
      "submission_num": "SR7159173",
      "submission_rec_date": "2025-11-24T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "filing-1"
    },
    {
      "_id": 129433,
      "file_name": "131500733.pdf",
      "company_num": "323825",
      "company_name": "INFINEON TECHNOLOGIES IRELAND LIMITED",
      "submission_num": "SR6326147",
      "submission_rec_date": "2025-08-05T00:00:00",
      "submission_eff_date": "2025-06-28T00:00:00",
      "submissions_accounts_to_date": "2024-09-30T00:00:00",
      "client_id": "infineon-technologies",
      "query_batch": "filing-1"
    },
    {
      "_id": 86229,
      "file_name": "132512926.pdf",
      "company_num": "509660",
      "company_name": "INFINEON TECHNOLOGIES SEMICONDUCTOR IRELAND LIMITED",
      "submission_num": "SR7261047",
      "submission_rec_date": "2025-11-25T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "infineon-technologies",
      "query_batch": "filing-1"
    },
    {
      "_id": 226720,
      "file_name": "132282765.pdf",
      "company_num": "21679",
      "company_name": "L.M. ERICSSON LIMITED",
      "submission_num": "SR7122350",
      "submission_rec_date": "2025-11-07T00:00:00",
      "submission_eff_date": "2025-09-28T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ericsson",
      "query_batch": "filing-1"
    },
    {
      "_id": 113028,
      "file_name": "132056073.pdf",
      "company_num": "61378",
      "company_name": "NOVO NORDISK LIMITED",
      "submission_num": "SR6958454",
      "submission_rec_date": "2025-11-12T00:00:00",
      "submission_eff_date": "2025-09-28T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "novo-nordisk",
      "query_batch": "filing-1"
    },
    {
      "_id": 138454,
      "file_name": "132429809.pdf",
      "company_num": "737423",
      "company_name": "NOVO NORDISK PRODUCTION IRELAND LIMITED",
      "submission_num": "SR6944225",
      "submission_rec_date": "2025-11-21T00:00:00",
      "submission_eff_date": "2025-09-27T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "novo-nordisk",
      "query_batch": "filing-1"
    },
    {
      "_id": 78487,
      "file_name": "131644870.pdf",
      "company_num": "422164",
      "company_name": "PAYPAL EUROPE SERVICES LIMITED",
      "submission_num": "SR6536719",
      "submission_rec_date": "2025-09-03T00:00:00",
      "submission_eff_date": "2025-08-27T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "paypal",
      "query_batch": "filing-1"
    },
    {
      "_id": 79352,
      "file_name": "131657409.pdf",
      "company_num": "646492",
      "company_name": "PAYPAL LIMITED",
      "submission_num": "SR6553450",
      "submission_rec_date": "2025-09-03T00:00:00",
      "submission_eff_date": "2025-08-27T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "paypal",
      "query_batch": "filing-1"
    },
    {
      "_id": 110447,
      "file_name": "132016915.pdf",
      "company_num": "746566",
      "company_name": "STRIPE INTERNATIONAL FINANCE COMPANY LIMITED",
      "submission_num": "SR6539794",
      "submission_rec_date": "2025-10-15T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "filing-1"
    },
    {
      "_id": 110382,
      "file_name": "132016129.pdf",
      "company_num": "513174",
      "company_name": "STRIPE PAYMENTS EUROPE, LIMITED",
      "submission_num": "SR6539358",
      "submission_rec_date": "2025-10-15T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "filing-1"
    },
    {
      "_id": 219422,
      "file_name": "131795365.pdf",
      "company_num": "550927",
      "company_name": "STRIPE PAYMENTS INTERNATIONAL HOLDINGS LIMITED",
      "submission_num": "SR6539659",
      "submission_rec_date": "2025-09-18T00:00:00",
      "submission_eff_date": "2025-09-16T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "filing-1"
    },
    {
      "_id": 110406,
      "file_name": "132016395.pdf",
      "company_num": "564555",
      "company_name": "STRIPE TECHNOLOGY COMPANY LIMITED",
      "submission_num": "SR6539494",
      "submission_rec_date": "2025-10-15T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "filing-1"
    },
    {
      "_id": 52864,
      "file_name": "132171700.pdf",
      "company_num": "599050",
      "company_name": "STRIPE TECHNOLOGY EUROPE, LIMITED",
      "submission_num": "SR6539620",
      "submission_rec_date": "2025-11-05T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "filing-1"
    },
    {
      "_id": 134147,
      "file_name": "131961054.pdf",
      "company_num": "760497",
      "company_name": "ANTHROPIC IRELAND, LIMITED",
      "submission_num": "SR6862913",
      "submission_rec_date": "2025-10-03T00:00:00",
      "submission_eff_date": "2025-09-22T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "anthropic",
      "query_batch": "filing-2"
    },
    {
      "_id": 196237,
      "file_name": "132338087.pdf",
      "company_num": "636906",
      "company_name": "DOTERRA GLOBAL LIMITED",
      "submission_num": "SR7062857",
      "submission_rec_date": "2025-11-06T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "doterra",
      "query_batch": "filing-2"
    },
    {
      "_id": 130047,
      "file_name": "131509537.pdf",
      "company_num": "478664",
      "company_name": "GE HEALTHCARE FUNDING IRELAND UNLIMITED COMPANY",
      "submission_num": "SR5910254",
      "submission_rec_date": "2025-06-19T00:00:00",
      "submission_eff_date": "2025-06-17T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ge-healthcare",
      "query_batch": "filing-2"
    },
    {
      "_id": 184213,
      "file_name": "131318734.pdf",
      "company_num": "166586",
      "company_name": "GE HEALTHCARE IRELAND LIMITED",
      "submission_num": "SR6044392",
      "submission_rec_date": "2025-07-11T00:00:00",
      "submission_eff_date": "2025-07-07T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ge-healthcare",
      "query_batch": "filing-2"
    },
    {
      "_id": 12169,
      "file_name": "131153163.pdf",
      "company_num": "594944",
      "company_name": "GE HEALTHCARE TREASURY SERVICES UNLIMITED COMPANY",
      "submission_num": "SR5910081",
      "submission_rec_date": "2025-06-19T00:00:00",
      "submission_eff_date": "2025-06-17T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "ge-healthcare",
      "query_batch": "filing-2"
    },
    {
      "_id": 139338,
      "file_name": "132437517.pdf",
      "company_num": "683776",
      "company_name": "MANNA DRONES NOMINEES LIMITED",
      "submission_num": "SR7228898",
      "submission_rec_date": "2025-11-21T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "manna-air-delivery",
      "query_batch": "filing-2"
    },
    {
      "_id": 106792,
      "file_name": "131576362.pdf",
      "company_num": "494068",
      "company_name": "MGS MFG. GROUP LIMITED",
      "submission_num": "SR6448222",
      "submission_rec_date": "2025-08-25T00:00:00",
      "submission_eff_date": "2025-06-30T00:00:00",
      "submissions_accounts_to_date": "2024-09-30T00:00:00",
      "client_id": "mgs",
      "query_batch": "filing-2"
    },
    {
      "_id": 132607,
      "file_name": "131944070.pdf",
      "company_num": "737350",
      "company_name": "OPENAI IRELAND LIMITED",
      "submission_num": "SR6189492",
      "submission_rec_date": "2025-07-25T00:00:00",
      "submission_eff_date": "2025-07-28T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "openai",
      "query_batch": "filing-2"
    },
    {
      "_id": 180834,
      "file_name": "130807226.pdf",
      "company_num": "228481",
      "company_name": "OPEN TEXT IRELAND LIMITED",
      "submission_num": "SR5307897",
      "submission_rec_date": "2025-04-14T00:00:00",
      "submission_eff_date": "2025-03-31T00:00:00",
      "submissions_accounts_to_date": "2024-06-30T00:00:00",
      "client_id": "opentext",
      "query_batch": "filing-2"
    },
    {
      "_id": 177476,
      "file_name": "130244996.pdf",
      "company_num": "316633",
      "company_name": "SONY INTERACTIVE ENTERTAINMENT IRELAND LIMITED",
      "submission_num": "SR4465963",
      "submission_rec_date": "2025-02-25T00:00:00",
      "submission_eff_date": "2024-12-31T00:00:00",
      "submissions_accounts_to_date": "2024-03-31T00:00:00",
      "client_id": "sony-interactive-entertainment",
      "query_batch": "filing-2"
    },
    {
      "_id": 104264,
      "file_name": "131541851.pdf",
      "company_num": "527068",
      "company_name": "QT TECHNOLOGIES IRELAND LIMITED",
      "submission_num": "SR5996271",
      "submission_rec_date": "2025-08-19T00:00:00",
      "submission_eff_date": "2025-06-29T00:00:00",
      "submissions_accounts_to_date": "2024-09-29T00:00:00",
      "client_id": "qualcomm",
      "query_batch": "filing-3"
    },
    {
      "_id": 168304,
      "file_name": "131922533.pdf",
      "company_num": "660578",
      "company_name": "NEOTOPE NEUROSCIENCE LIMITED",
      "submission_num": "SR6839328",
      "submission_rec_date": "2025-09-30T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "novo-nordisk",
      "query_batch": "filing-3"
    },
    {
      "_id": 53033,
      "file_name": "132174044.pdf",
      "company_num": "637935",
      "company_name": "EQUAL 1 LABORATORIES IRELAND LIMITED",
      "submission_num": "SR6977114",
      "submission_rec_date": "2025-11-16T00:00:00",
      "submission_eff_date": "2025-09-30T00:00:00",
      "submissions_accounts_to_date": "2024-12-31T00:00:00",
      "client_id": "equal1",
      "query_batch": "filing-4"
    },
    {
      "_id": 175655,
      "file_name": "130217389.pdf",
      "company_num": "698194",
      "company_name": "EQUAL 1 LABORATORIES IRELAND NOMINEES LIMITED",
      "submission_num": "SR4763157",
      "submission_rec_date": "2025-02-06T00:00:00",
      "submission_eff_date": "2024-12-16T00:00:00",
      "submissions_accounts_to_date": "2024-06-30T00:00:00",
      "client_id": "equal1",
      "query_batch": "filing-4"
    }
  ],
  "registry": [
    {
      "company_num": "16226",
      "company_name": "IBM IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2013-07-25T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "21679",
      "company_name": "L.M. ERICSSON LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "1964-07-01T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ericsson",
      "query_batch": "registry-1"
    },
    {
      "company_num": "61378",
      "company_name": "NOVO NORDISK LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2000-11-15T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "novo-nordisk",
      "query_batch": "registry-1"
    },
    {
      "company_num": "92815",
      "company_name": "IBM IRELAND PRODUCT DISTRIBUTION LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "1983-01-14T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "111917",
      "company_name": "ASTELLAS IRELAND CO., LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2005-09-30T00:00:00",
      "last_accounts_date": "2025-03-31T00:00:00",
      "client_id": "astellas-ireland",
      "query_batch": "registry-1"
    },
    {
      "company_num": "166586",
      "company_name": "GE HEALTHCARE IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2016-11-30T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ge-healthcare",
      "query_batch": "registry-1"
    },
    {
      "company_num": "175102",
      "company_name": "IBM INTERNATIONAL TREASURY SERVICES UNLIMITED COMPANY",
      "company_status": "Normal ",
      "company_type": "ULC - Private Unlimited Company",
      "company_name_eff_date": "2016-11-07T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "228481",
      "company_name": "OPEN TEXT IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2010-08-03T00:00:00",
      "last_accounts_date": "2025-06-30T00:00:00",
      "client_id": "opentext",
      "query_batch": "registry-1"
    },
    {
      "company_num": "274913",
      "company_name": "Freudenberg Medical Ireland LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2025-10-15T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "freudenberg-medical",
      "query_batch": "registry-1"
    },
    {
      "company_num": "316633",
      "company_name": "SONY INTERACTIVE ENTERTAINMENT IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2016-08-22T00:00:00",
      "last_accounts_date": "2025-03-31T00:00:00",
      "client_id": "sony-interactive-entertainment",
      "query_batch": "registry-1"
    },
    {
      "company_num": "323825",
      "company_name": "INFINEON TECHNOLOGIES IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2000-08-31T00:00:00",
      "last_accounts_date": "2025-09-30T00:00:00",
      "client_id": "infineon-technologies",
      "query_batch": "registry-1"
    },
    {
      "company_num": "397235",
      "company_name": "ASTELLAS PHARMA CO. LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2005-08-17T00:00:00",
      "last_accounts_date": "2026-03-31T00:00:00",
      "client_id": "astellas-ireland",
      "query_batch": "registry-1"
    },
    {
      "company_num": "422164",
      "company_name": "PAYPAL EUROPE SERVICES LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2006-06-20T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "paypal",
      "query_batch": "registry-1"
    },
    {
      "company_num": "478664",
      "company_name": "GE HEALTHCARE FUNDING IRELAND UNLIMITED COMPANY",
      "company_status": "Normal ",
      "company_type": "ULC - Private Unlimited Company",
      "company_name_eff_date": "2016-01-16T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ge-healthcare",
      "query_batch": "registry-1"
    },
    {
      "company_num": "494068",
      "company_name": "MGS MFG. GROUP LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2011-01-24T00:00:00",
      "last_accounts_date": "2025-09-30T00:00:00",
      "client_id": "mgs",
      "query_batch": "registry-1"
    },
    {
      "company_num": "509660",
      "company_name": "INFINEON TECHNOLOGIES SEMICONDUCTOR IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2024-03-26T00:00:00",
      "last_accounts_date": "2024-12-31T00:00:00",
      "client_id": "infineon-technologies",
      "query_batch": "registry-1"
    },
    {
      "company_num": "513174",
      "company_name": "STRIPE PAYMENTS EUROPE, LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2012-05-15T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "registry-1"
    },
    {
      "company_num": "550927",
      "company_name": "STRIPE PAYMENTS INTERNATIONAL HOLDINGS LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2014-10-13T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "registry-1"
    },
    {
      "company_num": "564555",
      "company_name": "STRIPE TECHNOLOGY COMPANY LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2015-07-08T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "registry-1"
    },
    {
      "company_num": "580201",
      "company_name": "IBM GLOBAL FINANCING IRELAND LIMITED",
      "company_status": "Dissolved PostMerger",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2016-04-06T00:00:00",
      "last_accounts_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "582634",
      "company_name": "IBM GF INTERNATIONAL TREASURY COMPANY DESIGNATED ACTIVITY COMPANY",
      "company_status": "Normal ",
      "company_type": "DAC - Designated Activity Company (limited by shares)",
      "company_name_eff_date": "2016-05-17T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "592230",
      "company_name": "IBM GLOBAL SERVICES LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2016-11-01T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "594944",
      "company_name": "GE HEALTHCARE TREASURY SERVICES UNLIMITED COMPANY",
      "company_status": "Normal ",
      "company_type": "ULC - Private Unlimited Company",
      "company_name_eff_date": "2018-11-06T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ge-healthcare",
      "query_batch": "registry-1"
    },
    {
      "company_num": "599050",
      "company_name": "STRIPE TECHNOLOGY EUROPE, LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2017-02-22T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "registry-1"
    },
    {
      "company_num": "603646",
      "company_name": "IBM RETIREMENT FUNDS SERVICES COMPANY LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2017-05-04T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "624989",
      "company_name": "ERICSSON SOFTWARE TECHNOLOGY IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2018-04-19T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ericsson",
      "query_batch": "registry-1"
    },
    {
      "company_num": "633514",
      "company_name": "IBM PDL INVESTMENTS III LIMITED",
      "company_status": "Dissolved PostMerger",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2018-09-06T00:00:00",
      "last_accounts_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "636906",
      "company_name": "DOTERRA GLOBAL LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2021-07-01T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "doterra",
      "query_batch": "registry-1"
    },
    {
      "company_num": "646492",
      "company_name": "PAYPAL LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2022-12-01T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "paypal",
      "query_batch": "registry-1"
    },
    {
      "company_num": "662127",
      "company_name": "IBM INVESTMENTS LIMITED",
      "company_status": "Dissolved PostMerger",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2019-12-09T00:00:00",
      "last_accounts_date": "2024-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "683776",
      "company_name": "MANNA DRONES NOMINEES LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2021-03-15T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "manna-air-delivery",
      "query_batch": "registry-1"
    },
    {
      "company_num": "684880",
      "company_name": "DEDALUS HEALTHCARE IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2021-04-01T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "dedalus",
      "query_batch": "registry-1"
    },
    {
      "company_num": "737350",
      "company_name": "OPENAI IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2023-03-24T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "openai",
      "query_batch": "registry-1"
    },
    {
      "company_num": "737423",
      "company_name": "NOVO NORDISK PRODUCTION IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2023-03-27T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "novo-nordisk",
      "query_batch": "registry-1"
    },
    {
      "company_num": "746566",
      "company_name": "STRIPE INTERNATIONAL FINANCE COMPANY LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2023-08-10T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "stripe",
      "query_batch": "registry-1"
    },
    {
      "company_num": "753662",
      "company_name": "IBM INTERNATIONAL INVESTMENTS I UNLIMITED COMPANY",
      "company_status": "Normal ",
      "company_type": "ULC - Private Unlimited Company",
      "company_name_eff_date": "2024-06-17T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "ibm",
      "query_batch": "registry-1"
    },
    {
      "company_num": "760497",
      "company_name": "ANTHROPIC IRELAND, LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2024-03-22T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "anthropic",
      "query_batch": "registry-1"
    },
    {
      "company_num": "527068",
      "company_name": "QT TECHNOLOGIES IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2013-05-02T00:00:00",
      "last_accounts_date": "2025-09-28T00:00:00",
      "client_id": "qualcomm",
      "query_batch": "registry-2"
    },
    {
      "company_num": "647967",
      "company_name": "MANNA DRONES LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2019-04-11T00:00:00",
      "last_accounts_date": "2024-12-31T00:00:00",
      "client_id": "manna-air-delivery",
      "query_batch": "registry-2"
    },
    {
      "company_num": "660578",
      "company_name": "NEOTOPE NEUROSCIENCE LIMITED",
      "company_status": "Liquidation",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2019-11-13T00:00:00",
      "last_accounts_date": "2024-12-31T00:00:00",
      "client_id": "novo-nordisk",
      "query_batch": "registry-2"
    },
    {
      "company_num": "774342",
      "company_name": "Hexis Health and Human Performance LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2024-11-20T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "hexis",
      "query_batch": "registry-2"
    },
    {
      "company_num": "776612",
      "company_name": "DATAVANT LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2024-12-05T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "datavant",
      "query_batch": "registry-2"
    },
    {
      "company_num": "637935",
      "company_name": "EQUAL 1 LABORATORIES IRELAND LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2018-11-16T00:00:00",
      "last_accounts_date": "2025-12-31T00:00:00",
      "client_id": "equal1",
      "query_batch": "registry-3"
    },
    {
      "company_num": "698194",
      "company_name": "EQUAL 1 LABORATORIES IRELAND NOMINEES LIMITED",
      "company_status": "Normal ",
      "company_type": "LTD - Private Company Limited by Shares",
      "company_name_eff_date": "2021-06-16T00:00:00",
      "last_accounts_date": "2025-06-30T00:00:00",
      "client_id": "equal1",
      "query_batch": "registry-3"
    }
  ]
}''')

