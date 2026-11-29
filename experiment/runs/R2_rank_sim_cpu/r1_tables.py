_SUG = 'C1OC(CO)C(O)C(O)C1O'
EXT = {
    # disaccharide / sugar-chain glycosides on O-H (rutinoside, neohesperidoside, sophoroside, hexosyl-pentoside)
    'e_rutinose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(COC2OC(C)C(O)C(O)C2O)C(O)C(O)C1O',
    'e_dihexose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(CO)C(O)C(O)C1OC1OC(CO)C(O)C(O)C1O',
    'e_hexpent_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(CO)C(O)C(O)C1OC1OCC(O)C(O)C1O',
    'e_derutinose': '[O:1]C1OC(COC2OC(C)C(O)C(O)C2O)C(O)C(O)C1O>>[O:1]',
    'e_dedihexose': '[O:1]C1OC(CO)C(O)C(O)C1OC1OC(CO)C(O)C(O)C1O>>[O:1]',
    # sugar on a sugar (extends an existing glycoside by one unit) and its removal
    'e_sugar_on_sugar_hex': '[O;H1;$(OC1OC(CO)C(O)C(O)C1O),$(OCC1OC(O*)C(O)C(O)C1O):1]>>[O:1]' + _SUG,
    'e_acylsugar_ester': '[C:1](=O)[OH]>>[C:1](=O)O' + _SUG,
    'e_de_acylsugar_ester': '[C:1](=O)O' + _SUG + '>>[C:1](=O)O',
    # acyl esters common in plants
    'e_sinapoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1cc(OC)c(O)c(OC)c1', 'e_desinapoyl': '[O:1]C(=O)C=Cc1cc(OC)c(O)c(OC)c1>>[O:1]',
    'e_cinnamoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1ccccc1', 'e_decinnamoyl': '[O:1]C(=O)C=Cc1ccccc1>>[O:1]',
    'e_hbenzoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)c1ccc(O)cc1', 'e_dehbenzoyl': '[O:1]C(=O)c1ccc(O)cc1>>[O:1]',
    'e_vanilloyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)c1ccc(O)c(OC)c1', 'e_devanilloyl': '[O:1]C(=O)c1ccc(O)c(OC)c1>>[O:1]',
    'e_angeloyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C(C)=CC', 'e_deangeloyl': '[O:1]C(=O)C(C)=CC>>[O:1]',
    'e_isobutyryl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C(C)C', 'e_deisobutyryl': '[O:1]C(=O)C(C)C>>[O:1]',
    'e_methylbutyryl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C(C)CC', 'e_demethylbutyryl': '[O:1]C(=O)C(C)CC>>[O:1]',
    'e_propionyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)CC', 'e_depropionyl': '[O:1]C(=O)CC>>[O:1]',
    'e_quinoyl_ester': '[C:1](=O)[OH]>>[C:1](=O)OC1CC(O)(C(=O)O)CC(O)C1O', 'e_dequinoyl': '[C:1](=O)OC1CC(O)(C(=O)O)CC(O)C1O>>[C:1](=O)O',
    # methyl ester / acid, amino-acid conjugates
    'e_methylester': '[C:1](=[O:2])[OH]>>[C:1](=[O:2])OC', 'e_demethylester': '[C:1](=[O:2])O[CH3]>>[C:1](=[O:2])O',
    'e_glycine_amide': '[C:1](=[O:2])[OH]>>[C:1](=[O:2])NCC(=O)O',
    # ring and redox chemistry
    'e_methylenedioxy': '[c:1]([OH1]):[c:2][OH1]>>[c:1]1:[c:2]OCO1', 'e_open_methylenedioxy': '[c:1]1:[c:2]O[CH2]O1>>[c:1](O):[c:2]O',
    'e_epoxide': '[C;!$(C=O):1]=[C;!$(C=O):2]>>[C:1]1O[C:2]1', 'e_deepoxide': '[C:1]1O[C:2]1>>[C:1]=[C:2]',
    'e_hydration': '[C;H1,H2:1]=[C;!$(C-[O,N]):2]>>[C:1][C:2]O', 'e_dehydration': '[C;H1,H2:1][C;!$(C=O):2][OH]>>[C:1]=[C:2]',
    'e_n_oxide': '[N;X3;H0;!$(N-C=[O,N,S]);!$(N-a);!$(N-[N,O,S]):1]>>[N+:1][O-]', 'e_de_n_oxide': '[N+:1][O-]>>[N:1]',
    'e_c_methyl_aliph': '[C;H2;!$(C=O);!$(C-[O,N]):1]>>[C:1]C',
    'e_geranyl_O': '[O;H1;!$(OC=O):1]>>[O:1]CC=C(C)CCC=C(C)C', 'e_degeranyl_O': '[O:1][CH2]C=C(C)CCC=C(C)C>>[O:1]',
    'e_geranyl_c': '[c;H1:1]>>[c:1]CC=C(C)CCC=C(C)C', 'e_degeranyl_c': '[c:1][CH2]C=C(C)CCC=C(C)C>>[c:1]',
    'e_sulfate_N': '[N;H1,H2;!$(NC=O):1]>>[N:1]S(=O)(=O)O',
    'e_bromo_c': '[c;H1:1]>>[c:1]Br', 'e_debromo_c': '[c:1]Br>>[c:1]',
}
