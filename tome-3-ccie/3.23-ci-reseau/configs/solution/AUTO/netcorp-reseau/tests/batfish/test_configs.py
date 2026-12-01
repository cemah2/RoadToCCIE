"""Lab 3.23 - analyse des configurations generees, AVANT tout deploiement (Batfish).

    BATFISH_HOST=127.0.0.1 pytest -v tests/batfish
"""
import os
import pathlib
import shutil
import tempfile

import pytest
from pybatfish.client.session import Session
from pybatfish.datamodel import HeaderConstraints

CONFIGS = pathlib.Path(__file__).resolve().parents[2] / "ansible" / "configs-generees"


@pytest.fixture(scope="module")
def bf():
    session = Session(host=os.environ.get("BATFISH_HOST", "127.0.0.1"))
    session.set_network("netcorp")
    with tempfile.TemporaryDirectory() as tmp:
        dest = pathlib.Path(tmp) / "configs"
        dest.mkdir()
        for f in CONFIGS.glob("*.cfg"):
            shutil.copy(f, dest)
        session.init_snapshot(tmp, name="candidat", overwrite=True)
    return session


def test_configurations_generees():
    assert len(list(CONFIGS.glob("*.cfg"))) >= 4, "07_generer_configs.yml n'a pas produit les configurations"


def test_pas_d_erreur_d_analyse(bf):
    df = bf.q.initIssues().answer().frame()
    erreurs = df[df["Type"].str.contains("error", case=False)]
    assert erreurs.empty, erreurs.to_string()


def test_references_definies(bf):
    df = bf.q.undefinedReferences().answer().frame()
    assert df.empty, df.to_string()


def test_adresses_uniques(bf):
    df = bf.q.ipOwners(duplicatesOnly=True).answer().frame()
    assert df.empty, df.to_string()


def test_sessions_ospf(bf):
    df = bf.q.ospfSessionCompatibility().answer().frame()
    assert len(df) >= 4, "deux sessions OSPF attendues (R1-R2, R1-R3), vues des deux cotes"
    assert set(df["Session_Status"]) == {"ESTABLISHED"}, df.to_string()


def test_visiteurs_joignent_le_coeur(bf):
    df = bf.q.traceroute(startLocation="@enter(r3[Ethernet0/1.30])",
                         headers=HeaderConstraints(srcIps="10.3.30.10", dstIps="10.255.0.1")).answer().frame()
    dispositions = {t.disposition for t in df.iloc[0]["Traces"]}
    assert dispositions == {"ACCEPTED"}, dispositions


@pytest.mark.parametrize("source, attendu", [("10.0.99.20", "PERMIT"), ("10.3.30.10", "DENY")])
def test_acces_d_administration(bf, source, attendu):
    df = bf.q.testFilters(headers=HeaderConstraints(srcIps=source, dstIps="10.255.0.1", applications=["ssh"]),
                          nodes="r1", filters="MGMT-ACCESS").answer().frame()
    assert df.iloc[0]["Action"] == attendu, df.to_string()
