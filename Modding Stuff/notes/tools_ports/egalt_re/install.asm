13a450: push r15
13a452: push r14
13a454: push r13
13a456: push r12
13a458: push rbp
13a459: push rdi
13a45a: push rsi
13a45b: push rbx
13a45c: sub rsp, 0x308
13a463: movaps xmmword ptr [rsp + 0x2f0], xmm6
13a46b: mov r12, rcx
13a46e: xor ecx, ecx
13a470: call qword ptr [rip + 0x123c232]   ; 13766a8
13a476: mov edx, dword ptr [rip + 0x5fc088]   ; 736504
13a47c: xor ecx, ecx
13a47e: lea r10, [rip + 0x5fc07b]   ; 736500
13a485: mov qword ptr [rip + 0x5fc084], rax   ; 736510
13a48c: mov rsi, rax
13a48f: lea rax, [rip + 0x1cd80a]   ; 307ca0
13a496: lea r8, [rax + 0xfc80]
13a49d: nop dword ptr [rax]
13a4a0: cmp edx, 0x3f
13a4a3: jg 0x2b5fca4c0
13a4a5: cmp dword ptr [rax + 4], 0x1ff
13a4ac: je 0x2b5fca6d0
13a4b2: add rax, 8
13a4b6: cmp r8, rax
13a4b9: jne 0x2b5fca4a5
13a4bb: nop dword ptr [rax + rax]
13a4c0: test cl, cl
13a4c2: je 0x2b5fca4ca
13a4c4: mov dword ptr [rip + 0x5fc03a], edx   ; 736504
13a4ca: mov qword ptr [rsp + 0x28], r12
13a4cf: lea r9, [rsp + 0x1e0]
13a4d7: lea r8, [rip + 0x15861f]   ; 292afd "VGDD2Mod_eg.ini"
13a4de: mov dword ptr [rsp + 0x20], 0x104
13a4e6: lea rdx, [rip + 0x158620]   ; 292b0d "EgAltIni"
13a4ed: lea rcx, [rip + 0x145b35]   ; 280029 "VGDD2Mod"
13a4f4: call 0x2b5ea8910   ; fn 18910
13a4f9: mov edx, 0x3a
13a4fe: lea rcx, [rsp + 0x1e0]
13a506: call 0x2b60fca50   ; fn 26ca50
13a50b: test rax, rax
13a50e: lea rax, [rip + 0x5fdd13]   ; 738228
13a515: mov qword ptr [rsp + 0x98], rax
13a51d: je 0x2b5fcc140
13a523: lea r9, [rsp + 0x1e0]
13a52b: lea r8, [rip + 0x133e2a]   ; 26e35c
13a532: mov edx, 0x104
13a537: mov rcx, rax
13a53a: call 0x2b60fc750   ; fn 26c750
13a53f: lea r9, [rip + 0x5fdce2]   ; 738228
13a546: mov r8d, 0x8000
13a54c: lea rdx, [rip + 0x45648d]   ; 5909e0
13a553: lea rcx, [rip + 0x14e2cf]   ; 288829 "EnergyGenerator"
13a55a: call qword ptr [rip + 0x123c168]   ; 13766c8
13a560: test eax, eax
13a562: je 0x2b5fca6f8
13a568: movzx eax, byte ptr [rip + 0x456471]   ; 5909e0
13a56f: lea rbx, [rip + 0x45646a]   ; 5909e0
13a576: lea rdi, [rip + 0x5fbf83]   ; 736500
13a57d: test al, al
13a57f: jne 0x2b5fca5a8
13a581: jmp 0x2b5fca6f8
13a586: nop word ptr cs:[rax + rax]
13a590: mov rcx, rbx
13a593: call 0x2b60fc930   ; fn 26c930
13a598: lea rbx, [rbx + rax + 1]
13a59d: movzx eax, byte ptr [rbx]
13a5a0: test al, al
13a5a2: je 0x2b5fca6f8
13a5a8: cmp dword ptr [rdi + 0x1d24], 0xff
13a5b2: jg 0x2b5fca6f8
13a5b8: mov dword ptr [rsp + 0x110], 0
13a5c3: mov dword ptr [rsp + 0x130], 0
13a5ce: mov dword ptr [rsp + 0x160], 0xffffffff
13a5d9: cmp al, 0x44
13a5db: jne 0x2b5fca590
13a5dd: lea rax, [rsp + 0x160]
13a5e5: lea rcx, [rbx + 1]
13a5e9: mov qword ptr [rsp + 0x28], rax
13a5ee: lea rax, [rsp + 0x130]
13a5f6: lea r9, [rsp + 0x110]
13a5fe: mov qword ptr [rsp + 0x20], rax
13a603: lea r8, [rsp + 0x1a0]
13a60b: lea rdx, [rip + 0x17b3f1]   ; 2b5a03 "%14[0-9]=%u,%u,%d"
13a612: call 0x2b60fc6e0   ; fn 26c6e0
13a617: cmp eax, 1
13a61a: jle 0x2b5fca590
13a620: lea rcx, [rsp + 0x1a0]
13a628: call 0x2b60fc930   ; fn 26c930
13a62d: cmp rax, 0xe
13a631: jne 0x2b5fca590
13a637: mov ecx, dword ptr [rsp + 0x110]
13a63e: call 0x2b5e95f10   ; fn 5f10
13a643: test eax, eax
13a645: je 0x2b5fca590
13a64b: movsxd rax, dword ptr [rdi + 0x1d24]
13a652: mov edx, 0x10
13a657: lea r9, [rsp + 0x1a0]
13a65f: lea r8, [rip + 0x133cf6]   ; 26e35c
13a666: imul rax, rax, 0x1c
13a66a: lea rcx, [rdi + rax + 0x124]
13a672: call 0x2b60fc750   ; fn 26c750
13a677: movsxd rdx, dword ptr [rdi + 0x1d24]
13a67e: movd xmm0, dword ptr [rsp + 0x110]
13a687: lea rcx, [rip + 0x5fbe76]   ; 736504
13a68e: movd xmm1, dword ptr [rsp + 0x130]
13a697: mov rax, rdx
13a69a: imul rdx, rdx, 0x1c
13a69e: punpckldq xmm0, xmm1
13a6a2: add eax, 1
13a6a5: movq qword ptr [rcx + rdx + 0x130], xmm0
13a6ae: mov ecx, dword ptr [rsp + 0x160]
13a6b5: mov dword ptr [rdi + 0x1d24], eax
13a6bb: mov dword ptr [rdi + rdx + 0x13c], ecx
13a6c2: jmp 0x2b5fca590
13a6c7: nop word ptr [rax + rax]
13a6d0: mov r9d, dword ptr [rax]
13a6d3: movsxd rcx, edx
13a6d6: add rax, 8
13a6da: add edx, 1
13a6dd: mov dword ptr [r10 + rcx*4 + 0x24], r9d
13a6e2: mov ecx, 1
13a6e7: cmp r8, rax
13a6ea: jne 0x2b5fca4a0
13a6f0: jmp 0x2b5fca4c4
13a6f5: nop dword ptr [rax]
13a6f8: mov edi, dword ptr [rip + 0x5fbe06]   ; 736504
13a6fe: xor ebx, ebx
13a700: lea rbp, [rip + 0x197319]   ; 2d1a20
13a707: mov rax, rbp
13a70a: test edi, edi
13a70c: lea rdi, [rbp + 0x1a0]
13a713: setg bl
13a716: nop word ptr cs:[rax + rax]
13a720: mov ecx, dword ptr [rax]
13a722: mov r11d, dword ptr [rax + 4]
13a726: mov rdx, rcx
13a729: cmp dword ptr [rsi + rcx], r11d
13a72d: je 0x2b5fca73d
13a72f: lea rcx, [rip + 0x17b2e2]   ; 2b5a18 "[EgAlt] reloc site +0x%X differs"
13a736: xor ebx, ebx
13a738: call 0x2b5e91540   ; fn 1540
13a73d: add rax, 8
13a741: cmp rdi, rax
13a744: jne 0x2b5fca720
13a746: lea rax, [rip + 0x18e373]   ; 2c8ac0
13a74d: mov qword ptr [rsp + 0x90], rax
13a755: jmp 0x2b5fca78a
13a757: nop word ptr [rax + rax]
13a760: cmp cl, 0xf
13a763: je 0x2b5fcaac0
13a769: mov rdx, qword ptr [rax]
13a76c: lea rcx, [rip + 0x17b2e0]   ; 2b5a53 "[EgAlt] switch %s ja differs"
13a773: add rax, 0x20
13a777: xor ebx, ebx
13a779: call 0x2b5e91540   ; fn 1540
13a77e: lea rcx, [rip + 0x18e43b]   ; 2c8bc0
13a785: cmp rcx, rax
13a788: je 0x2b5fca7f0
13a78a: mov edx, dword ptr [rax + 0xc]
13a78d: cmp byte ptr [rsi + rdx], 7
13a791: jne 0x2b5fca7a3
13a793: mov ecx, dword ptr [rax + 8]
13a796: mov rdx, rcx
13a799: cmp byte ptr [rsi + rcx], 0x83
13a79d: je 0x2b5fcaae0
13a7a3: mov rdx, qword ptr [rax]
13a7a6: lea rcx, [rip + 0x17b28c]   ; 2b5a39 "[EgAlt] switch %s differs"
13a7ad: xor ebx, ebx
13a7af: call 0x2b5e91540   ; fn 1540
13a7b4: mov edx, dword ptr [rax + 8]
13a7b7: lea ecx, [rdx + 3]
13a7ba: movzx ecx, byte ptr [rsi + rcx]
13a7be: cmp cl, 0x77
13a7c1: jne 0x2b5fca760
13a7c3: lea ecx, [rdx + 4]
13a7c6: movsx rcx, byte ptr [rsi + rcx]
13a7cb: lea rcx, [rcx + rdx + 5]
13a7d0: mov edx, dword ptr [rax + 0x18]
13a7d3: cmp rdx, rcx
13a7d6: jne 0x2b5fca769
13a7d8: add rax, 0x20
13a7dc: lea rcx, [rip + 0x18e3dd]   ; 2c8bc0
13a7e3: cmp rcx, rax
13a7e6: jne 0x2b5fca78a
13a7e8: nop dword ptr [rax + rax]
13a7f0: lea r8, [rip + 0x17b279]   ; 2b5a70 "BA B8 8F 00 00"
13a7f7: mov edx, 0x373cee
13a7fc: lea rcx, [rip + 0x141395]   ; 27bb98 "alloc"
13a803: call 0x2b5eb9750   ; fn 29750
13a808: lea r8, [rip + 0x17b270]   ; 2b5a7f "41 B8 08 00 00 00"
13a80f: mov edx, 0x36df77
13a814: lea rcx, [rip + 0x17b276]   ; 2b5a91 "ctor8"
13a81b: mov r14d, eax
13a81e: call 0x2b5eb9750   ; fn 29750
13a823: lea r8, [rip + 0x17b255]   ; 2b5a7f "41 B8 08 00 00 00"
13a82a: mov edx, 0x36eec5
13a82f: lea rcx, [rip + 0x17b261]   ; 2b5a97 "dtor8"
13a836: and r14d, eax
13a839: call 0x2b5eb9750   ; fn 29750
13a83e: and ebx, r14d
13a841: lea r8, [rip + 0x17b255]   ; 2b5a9d "41 83 BF 88 43 00 00 08"
13a848: mov edx, 0x1c7d60
13a84d: lea rcx, [rip + 0x17b261]   ; 2b5ab5 "ncat"
13a854: and ebx, eax
13a856: call 0x2b5eb9750   ; fn 29750
13a85b: lea r8, [rip + 0x17b258]   ; 2b5aba "83 FE 08"
13a862: mov edx, 0x1c7f97
13a867: lea rcx, [rip + 0x17b255]   ; 2b5ac3 "catloop"
13a86e: mov r13d, eax
13a871: call 0x2b5eb9750   ; fn 29750
13a876: and r13d, ebx
13a879: lea r8, [rip + 0x17b24b]   ; 2b5acb "83 C0 07"
13a880: mov edx, 0x1c94de
13a885: lea rcx, [rip + 0x17b248]   ; 2b5ad4 "tabs"
13a88c: and r13d, eax
13a88f: call 0x2b5eb9750   ; fn 29750
13a894: lea r8, [rip + 0x17b23e]   ; 2b5ad9 "C7 44 24 28 08 00 00 00"
13a89b: mov edx, 0x1c94c8
13a8a0: lea rcx, [rip + 0x17b24a]   ; 2b5af1 "tabrows"
13a8a7: mov ebx, eax
13a8a9: call 0x2b5eb9750   ; fn 29750
13a8ae: and ebx, r13d
13a8b1: lea r8, [rip + 0x17b241]   ; 2b5af9 "C1 E3 03"
13a8b8: mov edx, 0x1c9450
13a8bd: mov r14d, eax
13a8c0: lea rcx, [rip + 0x17b23b]   ; 2b5b02 "tabh"
13a8c7: call 0x2b5eb9750   ; fn 29750
13a8cc: and ebx, r14d
13a8cf: lea r8, [rip + 0x17b232]   ; 2b5b08 "49 8B CE E8 F2 D6 FF FF 48 63 C8 48 8D 14 49 49 8B 86 28 40 00 00 8B 1C 90"
13a8d6: mov edx, 0x1cae16
13a8db: lea rcx, [rip + 0x17b271]   ; 2b5b53 "gridid"
13a8e2: and ebx, eax
13a8e4: call 0x2b5eb9750   ; fn 29750
13a8e9: lea r8, [rip + 0x17b270]   ; 2b5b60 "48 8B CF E8 1C C4 FF FF 48 63 C8 48 8D 04 49 4C 8B 8F 28 40 00 00 45 8B 0C 81"
13a8f0: mov edx, 0x1cc0ec
13a8f5: lea rcx, [rip + 0x17b2b2]   ; 2b5bae "detailid"
13a8fc: and ebx, eax
13a8fe: call 0x2b5eb9750   ; fn 29750
13a903: lea r8, [rip + 0x17b2ad]   ; 2b5bb7 "E8 0D 26 0B 00"
13a90a: mov edx, 0x1cda5e
13a90f: lea rcx, [rip + 0x17b2b0]   ; 2b5bc6 "label"
13a916: and eax, ebx
13a918: mov r13d, eax
13a91b: call 0x2b5eb9750   ; fn 29750
13a920: lea r8, [rip + 0x173909]   ; 2ae230 "48 89 5C 24 08 57 48 83 EC 20 8B 19 48 8B 3D"
13a927: mov edx, 0x2773e0
13a92c: lea rcx, [rip + 0x17b299]   ; 2b5bcc "limit"
13a933: mov ebx, eax
13a935: call 0x2b5eb9750   ; fn 29750
13a93a: and ebx, r13d
13a93d: lea r8, [rip + 0x17b294]   ; 2b5bd8 "41 8B 56 F8 89 44 24 30 41 0F B7 06"
13a944: mov edx, 0x137a73
13a949: lea rcx, [rip + 0x17b2ac]   ; 2b5bfc "crest"
13a950: and ebx, eax
13a952: call 0x2b5eb9750   ; fn 29750
13a957: lea r8, [rip + 0x17b2aa]   ; 2b5c08 "41 0F BA F0 1F 4C 8B 15 ?? ?? ?? ?? B8 69 00 00 00"
13a95e: mov edx, 0xe99c0
13a963: lea rcx, [rip + 0x17b2d1]   ; 2b5c3b "cutin"
13a96a: mov r13d, eax
13a96d: call 0x2b5eb9750   ; fn 29750
13a972: and r13d, ebx
13a975: lea r8, [rip + 0x17b2c5]   ; 2b5c41 "89 54 24 10 48 89 4C 24 08"
13a97c: mov edx, 0x1c8510
13a981: lea rcx, [rip + 0x17b2d4]   ; 2b5c5c "c8510"
13a988: and r13d, eax
13a98b: call 0x2b5eb9750   ; fn 29750
13a990: lea r8, [rip + 0x17b2cb]   ; 2b5c62 "8B 91 A8 8F 00 00"
13a997: mov edx, 0x1c8d50
13a99c: lea rcx, [rip + 0x17b2d1]   ; 2b5c74 "cat"
13a9a3: mov ebx, eax
13a9a5: call 0x2b5eb9750   ; fn 29750
13a9aa: and ebx, r13d
13a9ad: lea r8, [rip + 0x1582a2]   ; 292c56 "0F BA F2 1F 81 FA 00 80 00 00"
13a9b4: mov edx, 0x49980
13a9b9: mov r14d, eax
13a9bc: lea rcx, [rip + 0x1582b1]   ; 292c74 "owned"
13a9c3: call 0x2b5eb9750   ; fn 29750
13a9c8: and ebx, r14d
13a9cb: lea r8, [rip + 0x1763fb]   ; 2b0dcd "48 63 C1 48 6B C8 78"
13a9d2: mov edx, 0x280070
13a9d7: lea rcx, [rip + 0x17b29a]   ; 2b5c78 "labelfn"
13a9de: and ebx, eax
13a9e0: call 0x2b5eb9750   ; fn 29750
13a9e5: lea r8, [rip + 0x17b294]   ; 2b5c80 "89 4C 24 70 48 8D 54 24 20"
13a9ec: mov edx, 0x1c9526
13a9f1: lea rcx, [rip + 0x17b2a3]   ; 2b5c9b "tabmouse"
13a9f8: and ebx, eax
13a9fa: call 0x2b5eb9750   ; fn 29750
13a9ff: lea r8, [rip + 0x17b29e]   ; 2b5ca4 "0F BF 40 0E 41 0F AF C7"
13aa06: mov edx, 0x1cd881
13aa0b: lea rcx, [rip + 0x17b2aa]   ; 2b5cbc "tabstep"
13aa12: and ebx, eax
13aa14: mov dword ptr [rsp + 0xd8], ebx
13aa1b: call 0x2b5eb9750   ; fn 29750
13aa20: lea r8, [rip + 0x17b29d]   ; 2b5cc4 "48 8B CE E8 56 01 0C 00"
13aa27: mov edx, 0x1cd212
13aa2c: lea rcx, [rip + 0x17b2a9]   ; 2b5cdc "rowend"
13aa33: mov r15d, eax
13aa36: call 0x2b5eb9750   ; fn 29750
13aa3b: and r15d, eax
13aa3e: lea rax, [rip + 0x18e02b]   ; 2c8a70
13aa45: mov qword ptr [rsp + 0x88], rax
13aa4d: mov rbx, rax
13aa50: mov edx, dword ptr [rbx]
13aa52: lea r8, [rip + 0x17b28a]   ; 2b5ce3 "41 0F BF 44 24 0C"
13aa59: lea rcx, [rip + 0x17b295]   ; 2b5cf5 "pitch"
13aa60: add rbx, 4
13aa64: call 0x2b5eb9750   ; fn 29750
13aa69: and r15d, eax
13aa6c: lea rax, [rip + 0x18e019]   ; 2c8a8c "select"
13aa73: cmp rax, rbx
13aa76: jne 0x2b5fcaa50
13aa78: mov r11d, dword ptr [rsp + 0xd8]
13aa80: lea rdx, [rip + 0x17a8ea]   ; 2b5371 "site check failed"
13aa87: mov dword ptr [rip + 0x5fba77], 9   ; 736508
13aa91: test r11d, r11d
13aa94: jne 0x2b5fcaaf6
13aa96: movaps xmm6, xmmword ptr [rsp + 0x2f0]
13aa9e: lea rcx, [rip + 0x17b3e3]   ; 2b5e88 "[EgAlt] Energy Generator tab: NOT installed (%s)"
13aaa5: add rsp, 0x308
13aaac: pop rbx
13aaad: pop rsi
13aaae: pop rdi
13aaaf: pop rbp
13aab0: pop r12
13aab2: pop r13
13aab4: pop r14
13aab6: pop r15
13aab8: jmp 0x2b5e91540
13aabd: nop dword ptr [rax]
13aac0: lea ecx, [rdx + 4]
13aac3: cmp byte ptr [rsi + rcx], 0x87
13aac7: jne 0x2b5fca769
13aacd: movsxd rcx, dword ptr [rsi + rdx + 5]
13aad2: lea rcx, [rdx + rcx + 9]
13aad7: jmp 0x2b5fca7d0
13aadc: nop dword ptr [rax]
13aae0: mov ecx, dword ptr [rax + 0x10]
13aae3: mov r10d, dword ptr [rax + 0x14]
13aae7: cmp dword ptr [rsi + rcx], r10d
13aaeb: jne 0x2b5fca7a3
13aaf1: jmp 0x2b5fca7b7
13aaf6: mov r9, r12
13aaf9: mov r8d, 1
13aaff: lea rdx, [rip + 0x17b1f5]   ; 2b5cfb "TokenTab"
13ab06: lea rcx, [rip + 0x14551c]   ; 280029 "VGDD2Mod"
13ab0d: call 0x2b5edae80   ; fn 4ae80
13ab12: test eax, eax
13ab14: je 0x2b5fcab5c
13ab16: mov r9, r12
13ab19: mov r8d, 1
13ab1f: lea rdx, [rip + 0x158000]   ; 292b26 "TokenAlt"
13ab26: lea rcx, [rip + 0x1454fc]   ; 280029 "VGDD2Mod"
13ab2d: call 0x2b5edae80   ; fn 4ae80
13ab32: test eax, eax
13ab34: je 0x2b5fcab5c
13ab36: mov dword ptr [rip + 0x5dade0], 0   ; 715920
13ab40: test r15d, r15d
13ab43: jne 0x2b5fcc16d
13ab49: lea rdx, [rip + 0x17a7ab]   ; 2b52fb "tab layout sites differ"
13ab50: lea rcx, [rip + 0x17b2e1]   ; 2b5e38 "[EgAlt] Tokens tab: NOT installed (%s) - Change Accessories keeps 9 categories"
13ab57: call 0x2b5e91540   ; fn 1540
13ab5c: mov r14d, dword ptr [rip + 0x5fb9a5]   ; 736508
13ab63: mov rcx, rsi
13ab66: call 0x2b5ea4ef0   ; fn 14ef0
13ab6b: mov qword ptr [rsp + 0x48], rax
13ab70: test rax, rax
13ab73: je 0x2b5fcc28e
13ab79: mov r13, qword ptr [rsp + 0x48]
13ab7e: mov edx, 0x2010
13ab83: lea rax, [rsi + 0x1c8510]
13ab8a: mov ecx, 1
13ab8f: mov qword ptr [rip + 0x5fd7a2], rax   ; 738338
13ab96: lea rax, [rsi + 0x1c8d50]
13ab9d: lea r12, [rip + 0x17a7df]   ; 2b5383 "48 8B CB 41 8B D0"
13aba4: mov qword ptr [rip + 0x5fd795], rax   ; 738340
13abab: lea rax, [rsi + 0x49980]
13abb2: mov qword ptr [rip + 0x5fd78f], rax   ; 738348
13abb9: lea rax, [rsi + 0x280070]
13abc0: mov qword ptr [rip + 0x5fd789], rax   ; 738350
13abc7: movsxd rax, dword ptr [rsi + 0x2773ef]
13abce: mov qword ptr [rip + 0x5fb943], r13   ; 736518
13abd5: lea rax, [rsi + rax + 0x2773f3]
13abdd: mov qword ptr [rip + 0x5fd74c], rax   ; 738330
13abe4: call 0x2b60fca80   ; fn 26ca80
13abe9: lea r8, [rsp + 0x1a0]
13abf1: lea rdx, [rip + 0x156a67]   ; 29165f "%2x"
13abf8: mov rbx, rax
13abfb: mov qword ptr [rax + 0x2008], r13
13ac02: lea rcx, [rip + 0x17b2b0]   ; 2b5eb9
13ac09: mov dword ptr [rax + 0x2004], 1
13ac13: movsxd rax, dword ptr [rax + 0x2000]
13ac1a: add rax, r13
13ac1d: mov qword ptr [rsp + 0x50], rax
13ac22: call 0x2b60fc6e0   ; fn 26c6e0
13ac27: movsxd rdx, dword ptr [rbx + 0x2000]
13ac2e: mov ecx, dword ptr [rsp + 0x1a0]
13ac35: lea r8, [rsp + 0x1a0]
13ac3d: lea eax, [rdx + 1]
13ac40: mov dword ptr [rbx + 0x2000], eax
13ac46: cdqe 
13ac48: mov byte ptr [rbx + rdx], cl
13ac4b: mov edx, dword ptr [rip + 0x5fb8b3]   ; 736504
13ac51: lea rcx, [rip + 0x17b264]   ; 2b5ebc
13ac58: lea edx, [rdx + rdx + 1]
13ac5c: mov dword ptr [rbx + rax], edx
13ac5f: lea rdx, [rip + 0x1569f9]   ; 29165f "%2x"
13ac66: add dword ptr [rbx + 0x2000], 4
13ac6d: call 0x2b60fc6e0   ; fn 26c6e0
13ac72: movsxd rdx, dword ptr [rbx + 0x2000]
13ac79: mov ecx, dword ptr [rsp + 0x1a0]
13ac80: lea eax, [rdx + 1]
13ac83: mov dword ptr [rbx + 0x2000], eax
13ac89: cdqe 
13ac8b: mov byte ptr [rbx + rdx], cl
13ac8e: add rax, qword ptr [rbx + 0x2008]
13ac95: mov qword ptr [rsp + 0x58], rax
13ac9a: mov eax, 0x34
13ac9f: jmp 0x2b5fcace6
13aca1: nop dword ptr [rax]
13aca8: mov rcx, r12
13acab: lea rdx, [rip + 0x1569ad]   ; 29165f "%2x"
13acb2: add r12, 2
13acb6: lea r8, [rsp + 0x1a0]
13acbe: call 0x2b60fc6e0   ; fn 26c6e0
13acc3: movsxd rax, dword ptr [rbx + 0x2000]
13acca: mov edx, dword ptr [rsp + 0x1a0]
13acd1: lea ecx, [rax + 1]
13acd4: mov dword ptr [rbx + 0x2000], ecx
13acda: mov byte ptr [rbx + rax], dl
13acdd: movzx eax, byte ptr [r12]
13ace2: test al, al
13ace4: je 0x2b5fcacf8
13ace6: cmp al, 0x20
13ace8: jne 0x2b5fcaca8
13acea: movzx eax, byte ptr [r12 + 1]
13acf0: add r12, 1
13acf4: test al, al
13acf6: jne 0x2b5fcace6
13acf8: lea rdx, [rip - 0xf2d1f]   ; 47fe0
13acff: mov rcx, rbx
13ad02: lea r12, [rip + 0x17a68c]   ; 2b5395 "41 88 C3 E9"
13ad09: call 0x2b5f17450   ; fn 87450
13ad0e: mov eax, 0x34
13ad13: jmp 0x2b5fcad56
13ad15: nop dword ptr [rax]
13ad18: mov rcx, r12
13ad1b: lea rdx, [rip + 0x15693d]   ; 29165f "%2x"
13ad22: add r12, 2
13ad26: lea r8, [rsp + 0x1a0]
13ad2e: call 0x2b60fc6e0   ; fn 26c6e0
13ad33: movsxd rax, dword ptr [rbx + 0x2000]
13ad3a: mov edx, dword ptr [rsp + 0x1a0]
13ad41: lea ecx, [rax + 1]
13ad44: mov dword ptr [rbx + 0x2000], ecx
13ad4a: mov byte ptr [rbx + rax], dl
13ad4d: movzx eax, byte ptr [r12]
13ad52: test al, al
13ad54: je 0x2b5fcad68
13ad56: cmp al, 0x20
13ad58: jne 0x2b5fcad18
13ad5a: movzx eax, byte ptr [r12 + 1]
13ad60: add r12, 1
13ad64: test al, al
13ad66: jne 0x2b5fcad56
13ad68: movsxd rdx, dword ptr [rbx + 0x2000]
13ad6f: mov rax, qword ptr [rbx + 0x2008]
13ad76: lea r10, [rsi + 0x1c9131]
13ad7d: lea r12, [rip + 0x17a61d]   ; 2b53a1 "48 8B CF 48 8B 94 EF"
13ad84: mov qword ptr [rsp + 0xa8], r10
13ad8c: lea rcx, [rax + rdx + 4]
13ad91: mov rax, r10
13ad94: sub rax, rcx
13ad97: movsxd rcx, eax
13ad9a: cmp rcx, rax
13ad9d: sete cl
13ada0: movzx ecx, cl
13ada3: and dword ptr [rbx + 0x2004], ecx
13ada9: mov dword ptr [rbx + rdx], eax
13adac: mov eax, dword ptr [rbx + 0x2000]
13adb2: add eax, 4
13adb5: mov dword ptr [rbx + 0x2000], eax
13adbb: cdqe 
13adbd: add rax, qword ptr [rbx + 0x2008]
13adc4: mov qword ptr [rsp + 0xa0], rax
13adcc: mov eax, 0x34
13add1: jmp 0x2b5fcae16
13add3: nop dword ptr [rax + rax]
13add8: mov rcx, r12
13addb: lea rdx, [rip + 0x15687d]   ; 29165f "%2x"
13ade2: add r12, 2
13ade6: lea r8, [rsp + 0x1a0]
13adee: call 0x2b60fc6e0   ; fn 26c6e0
13adf3: movsxd rax, dword ptr [rbx + 0x2000]
13adfa: mov edx, dword ptr [rsp + 0x1a0]
13ae01: lea ecx, [rax + 1]
13ae04: mov dword ptr [rbx + 0x2000], ecx
13ae0a: mov byte ptr [rbx + rax], dl
13ae0d: movzx eax, byte ptr [r12]
13ae12: test al, al
13ae14: je 0x2b5fcae28
13ae16: cmp al, 0x20
13ae18: jne 0x2b5fcadd8
13ae1a: movzx eax, byte ptr [r12 + 1]
13ae20: add r12, 1
13ae24: test al, al
13ae26: jne 0x2b5fcae16
13ae28: movsxd rax, dword ptr [rbx + 0x2000]
13ae2f: lea r12, [rip + 0x17a580]   ; 2b53b6 "42 8B 14 B2"
13ae36: mov dword ptr [rbx + rax], 0x8fd0
13ae3d: mov eax, 0x34
13ae42: add dword ptr [rbx + 0x2000], 4
13ae49: jmp 0x2b5fcae8e
13ae4b: nop dword ptr [rax + rax]
13ae50: mov rcx, r12
13ae53: lea rdx, [rip + 0x156805]   ; 29165f "%2x"
13ae5a: add r12, 2
13ae5e: lea r8, [rsp + 0x1a0]
13ae66: call 0x2b60fc6e0   ; fn 26c6e0
13ae6b: movsxd rax, dword ptr [rbx + 0x2000]
13ae72: mov edx, dword ptr [rsp + 0x1a0]
13ae79: lea ecx, [rax + 1]
13ae7c: mov dword ptr [rbx + 0x2000], ecx
13ae82: mov byte ptr [rbx + rax], dl
13ae85: movzx eax, byte ptr [r12]
13ae8a: test al, al
13ae8c: je 0x2b5fcaea0
13ae8e: cmp al, 0x20
13ae90: jne 0x2b5fcae50
13ae92: movzx eax, byte ptr [r12 + 1]
13ae98: add r12, 1
13ae9c: test al, al
13ae9e: jne 0x2b5fcae8e
13aea0: lea rdx, [rip - 0xdda17]   ; 5d490
13aea7: mov rcx, rbx
13aeaa: lea r13, [rsi + 0x1c9cd4]
13aeb1: call 0x2b5f17450   ; fn 87450
13aeb6: lea rdx, [rip + 0x1567a2]   ; 29165f "%2x"
13aebd: lea rcx, [rip + 0x16a996]   ; 2a585a
13aec4: lea r8, [rsp + 0x1a0]
13aecc: lea r12, [rip + 0x17a4ef]   ; 2b53c2 "48 8B CB 8B D7 4C 8B 84 F3"
13aed3: call 0x2b60fc6e0   ; fn 26c6e0
13aed8: movsxd rdx, dword ptr [rbx + 0x2000]
13aedf: mov ecx, dword ptr [rsp + 0x1a0]
13aee6: lea eax, [rdx + 1]
13aee9: mov dword ptr [rbx + 0x2000], eax
13aeef: cdqe 
13aef1: mov byte ptr [rbx + rdx], cl
13aef4: mov rdx, qword ptr [rbx + 0x2008]
13aefb: lea rcx, [rdx + rax + 4]
13af00: mov rdx, r13
13af03: sub rdx, rcx
13af06: movsxd rcx, edx
13af09: cmp rcx, rdx
13af0c: sete cl
13af0f: movzx ecx, cl
13af12: and dword ptr [rbx + 0x2004], ecx
13af18: mov dword ptr [rbx + rax], edx
13af1b: mov eax, dword ptr [rbx + 0x2000]
13af21: add eax, 4
13af24: mov dword ptr [rbx + 0x2000], eax
13af2a: cdqe 
13af2c: add rax, qword ptr [rbx + 0x2008]
13af33: mov qword ptr [rsp + 0x60], rax
13af38: mov eax, 0x34
13af3d: jmp 0x2b5fcaf7e
13af3f: nop 
13af40: mov rcx, r12
13af43: lea rdx, [rip + 0x156715]   ; 29165f "%2x"
13af4a: add r12, 2
13af4e: lea r8, [rsp + 0x1a0]
13af56: call 0x2b60fc6e0   ; fn 26c6e0
13af5b: movsxd rax, dword ptr [rbx + 0x2000]
13af62: mov edx, dword ptr [rsp + 0x1a0]
13af69: lea ecx, [rax + 1]
13af6c: mov dword ptr [rbx + 0x2000], ecx
13af72: mov byte ptr [rbx + rax], dl
13af75: movzx eax, byte ptr [r12]
13af7a: test al, al
13af7c: je 0x2b5fcaf90
13af7e: cmp al, 0x20
13af80: jne 0x2b5fcaf40
13af82: movzx eax, byte ptr [r12 + 1]
13af88: add r12, 1
13af8c: test al, al
13af8e: jne 0x2b5fcaf7e
13af90: movsxd rax, dword ptr [rbx + 0x2000]
13af97: lea rdx, [rip - 0xe2b1e]   ; 58480
13af9e: mov rcx, rbx
13afa1: lea r12, [rip + 0x17a435]   ; 2b53dd "48 8B CF 8B D3"
13afa8: mov dword ptr [rbx + rax], 0x8fd0
13afaf: add dword ptr [rbx + 0x2000], 4
13afb6: call 0x2b5f17450   ; fn 87450
13afbb: lea rdx, [rip + 0x15669d]   ; 29165f "%2x"
13afc2: lea rcx, [rip + 0x16a891]   ; 2a585a
13afc9: lea r8, [rsp + 0x1a0]
13afd1: call 0x2b60fc6e0   ; fn 26c6e0
13afd6: movsxd rdx, dword ptr [rbx + 0x2000]
13afdd: mov ecx, dword ptr [rsp + 0x1a0]
13afe4: lea r10, [rsi + 0x1cb7af]
13afeb: mov qword ptr [rsp + 0x40], r10
13aff0: lea eax, [rdx + 1]
13aff3: mov dword ptr [rbx + 0x2000], eax
13aff9: cdqe 
13affb: mov byte ptr [rbx + rdx], cl
13affe: mov rdx, qword ptr [rbx + 0x2008]
13b005: lea rcx, [rdx + rax + 4]
13b00a: mov rdx, r10
13b00d: sub rdx, rcx
13b010: movsxd rcx, edx
13b013: cmp rcx, rdx
13b016: sete cl
13b019: movzx ecx, cl
13b01c: and dword ptr [rbx + 0x2004], ecx
13b022: mov dword ptr [rbx + rax], edx
13b025: mov eax, dword ptr [rbx + 0x2000]
13b02b: add eax, 4
13b02e: mov dword ptr [rbx + 0x2000], eax
13b034: cdqe 
13b036: add rax, qword ptr [rbx + 0x2008]
13b03d: mov qword ptr [rsp + 0x68], rax
13b042: mov eax, 0x34
13b047: jmp 0x2b5fcb08e
13b049: nop dword ptr [rax]
13b050: mov rcx, r12
13b053: lea rdx, [rip + 0x156605]   ; 29165f "%2x"
13b05a: add r12, 2
13b05e: lea r8, [rsp + 0x1a0]
13b066: call 0x2b60fc6e0   ; fn 26c6e0
13b06b: movsxd rax, dword ptr [rbx + 0x2000]
13b072: mov edx, dword ptr [rsp + 0x1a0]
13b079: lea ecx, [rax + 1]
13b07c: mov dword ptr [rbx + 0x2000], ecx
13b082: mov byte ptr [rbx + rax], dl
13b085: movzx eax, byte ptr [r12]
13b08a: test al, al
13b08c: je 0x2b5fcb0a0
13b08e: cmp al, 0x20
13b090: jne 0x2b5fcb050
13b092: movzx eax, byte ptr [r12 + 1]
13b098: add r12, 1
13b09c: test al, al
13b09e: jne 0x2b5fcb08e
13b0a0: lea rdx, [rip - 0xe2cb7]   ; 583f0
13b0a7: mov rcx, rbx
13b0aa: lea r12, [rip + 0x17a33b]   ; 2b53ec "40 88 C6 E9"
13b0b1: call 0x2b5f17450   ; fn 87450
13b0b6: mov eax, 0x34
13b0bb: jmp 0x2b5fcb0fe
13b0bd: nop dword ptr [rax]
13b0c0: mov rcx, r12
13b0c3: lea rdx, [rip + 0x156595]   ; 29165f "%2x"
13b0ca: add r12, 2
13b0ce: lea r8, [rsp + 0x1a0]
13b0d6: call 0x2b60fc6e0   ; fn 26c6e0
13b0db: movsxd rax, dword ptr [rbx + 0x2000]
13b0e2: mov edx, dword ptr [rsp + 0x1a0]
13b0e9: lea ecx, [rax + 1]
13b0ec: mov dword ptr [rbx + 0x2000], ecx
13b0f2: mov byte ptr [rbx + rax], dl
13b0f5: movzx eax, byte ptr [r12]
13b0fa: test al, al
13b0fc: je 0x2b5fcb110
13b0fe: cmp al, 0x20
13b100: jne 0x2b5fcb0c0
13b102: movzx eax, byte ptr [r12 + 1]
13b108: add r12, 1
13b10c: test al, al
13b10e: jne 0x2b5fcb0fe
13b110: movsxd rdx, dword ptr [rbx + 0x2000]
13b117: mov rax, qword ptr [rbx + 0x2008]
13b11e: lea r10, [rsi + 0x1cd4d8]
13b125: lea r12, [rip + 0x17a2cc]   ; 2b53f8 "49 8B CE"
13b12c: mov qword ptr [rsp + 0xb0], r10
13b134: lea rcx, [rax + rdx + 4]
13b139: mov rax, r10
13b13c: sub rax, rcx
13b13f: movsxd rcx, eax
13b142: cmp rcx, rax
13b145: sete cl
13b148: movzx ecx, cl
13b14b: and dword ptr [rbx + 0x2004], ecx
13b151: mov dword ptr [rbx + rdx], eax
13b154: mov eax, dword ptr [rbx + 0x2000]
13b15a: add eax, 4
13b15d: mov dword ptr [rsp + 0xfc], eax
13b164: mov dword ptr [rbx + 0x2000], eax
13b16a: mov rax, qword ptr [rbx + 0x2008]
13b171: mov qword ptr [rsp + 0xb8], rax
13b179: mov eax, 0x34
13b17e: jmp 0x2b5fcb1be
13b180: mov rcx, r12
13b183: lea rdx, [rip + 0x1564d5]   ; 29165f "%2x"
13b18a: add r12, 2
13b18e: lea r8, [rsp + 0x1a0]
13b196: call 0x2b60fc6e0   ; fn 26c6e0
13b19b: movsxd rax, dword ptr [rbx + 0x2000]
13b1a2: mov edx, dword ptr [rsp + 0x1a0]
13b1a9: lea ecx, [rax + 1]
13b1ac: mov dword ptr [rbx + 0x2000], ecx
13b1b2: mov byte ptr [rbx + rax], dl
13b1b5: movzx eax, byte ptr [r12]
13b1ba: test al, al
13b1bc: je 0x2b5fcb1d0
13b1be: cmp al, 0x20
13b1c0: jne 0x2b5fcb180
13b1c2: movzx eax, byte ptr [r12 + 1]
13b1c8: add r12, 1
13b1cc: test al, al
13b1ce: jne 0x2b5fcb1be
13b1d0: lea rdx, [rip - 0x89557]   ; b1c80
13b1d7: mov rcx, rbx
13b1da: lea r12, [rip + 0x17a220]   ; 2b5401 "8B D8 E9"
13b1e1: call 0x2b5f17450   ; fn 87450
13b1e6: mov eax, 0x38
13b1eb: jmp 0x2b5fcb22e
13b1ed: nop dword ptr [rax]
13b1f0: mov rcx, r12
13b1f3: lea rdx, [rip + 0x156465]   ; 29165f "%2x"
13b1fa: add r12, 2
13b1fe: lea r8, [rsp + 0x1a0]
13b206: call 0x2b60fc6e0   ; fn 26c6e0
13b20b: movsxd rax, dword ptr [rbx + 0x2000]
13b212: mov edx, dword ptr [rsp + 0x1a0]
13b219: lea ecx, [rax + 1]
13b21c: mov dword ptr [rbx + 0x2000], ecx
13b222: mov byte ptr [rbx + rax], dl
13b225: movzx eax, byte ptr [r12]
13b22a: test al, al
13b22c: je 0x2b5fcb240
13b22e: cmp al, 0x20
13b230: jne 0x2b5fcb1f0
13b232: movzx eax, byte ptr [r12 + 1]
13b238: add r12, 1
13b23c: test al, al
13b23e: jne 0x2b5fcb22e
13b240: movsxd rdx, dword ptr [rbx + 0x2000]
13b247: mov rcx, qword ptr [rbx + 0x2008]
13b24e: lea rax, [rsi + 0x1cae2f]
13b255: lea r12, [rip + 0x17a1ae]   ; 2b540a "48 8B CF"
13b25c: lea rcx, [rcx + rdx + 4]
13b261: sub rax, rcx
13b264: movsxd rcx, eax
13b267: cmp rcx, rax
13b26a: sete cl
13b26d: movzx ecx, cl
13b270: and dword ptr [rbx + 0x2004], ecx
13b276: mov dword ptr [rbx + rdx], eax
13b279: mov eax, dword ptr [rbx + 0x2000]
13b27f: add eax, 4
13b282: mov dword ptr [rsp + 0xf8], eax
13b289: mov dword ptr [rbx + 0x2000], eax
13b28f: mov rax, qword ptr [rbx + 0x2008]
13b296: mov qword ptr [rsp + 0xc0], rax
13b29e: mov eax, 0x34
13b2a3: jmp 0x2b5fcb2e6
13b2a5: nop dword ptr [rax]
13b2a8: mov rcx, r12
13b2ab: lea rdx, [rip + 0x1563ad]   ; 29165f "%2x"
13b2b2: add r12, 2
13b2b6: lea r8, [rsp + 0x1a0]
13b2be: call 0x2b60fc6e0   ; fn 26c6e0
13b2c3: movsxd rax, dword ptr [rbx + 0x2000]
13b2ca: mov edx, dword ptr [rsp + 0x1a0]
13b2d1: lea ecx, [rax + 1]
13b2d4: mov dword ptr [rbx + 0x2000], ecx
13b2da: mov byte ptr [rbx + rax], dl
13b2dd: movzx eax, byte ptr [r12]
13b2e2: test al, al
13b2e4: je 0x2b5fcb2f8
13b2e6: cmp al, 0x20
13b2e8: jne 0x2b5fcb2a8
13b2ea: movzx eax, byte ptr [r12 + 1]
13b2f0: add r12, 1
13b2f4: test al, al
13b2f6: jne 0x2b5fcb2e6
13b2f8: lea rdx, [rip - 0x8967f]   ; b1c80
13b2ff: mov rcx, rbx
13b302: lea r12, [rip + 0x17a10a]   ; 2b5413 "44 8B C8 E9"
13b309: call 0x2b5f17450   ; fn 87450
13b30e: mov eax, 0x34
13b313: jmp 0x2b5fcb356
13b315: nop dword ptr [rax]
13b318: mov rcx, r12
13b31b: lea rdx, [rip + 0x15633d]   ; 29165f "%2x"
13b322: add r12, 2
13b326: lea r8, [rsp + 0x1a0]
13b32e: call 0x2b60fc6e0   ; fn 26c6e0
13b333: movsxd rax, dword ptr [rbx + 0x2000]
13b33a: mov edx, dword ptr [rsp + 0x1a0]
13b341: lea ecx, [rax + 1]
13b344: mov dword ptr [rbx + 0x2000], ecx
13b34a: mov byte ptr [rbx + rax], dl
13b34d: movzx eax, byte ptr [r12]
13b352: test al, al
13b354: je 0x2b5fcb368
13b356: cmp al, 0x20
13b358: jne 0x2b5fcb318
13b35a: movzx eax, byte ptr [r12 + 1]
13b360: add r12, 1
13b364: test al, al
13b366: jne 0x2b5fcb356
13b368: movsxd rdx, dword ptr [rbx + 0x2000]
13b36f: mov rcx, qword ptr [rbx + 0x2008]
13b376: lea rax, [rsi + 0x1cc106]
13b37d: lea r12, [rip + 0x158884]   ; 293c08 "48 B8"
13b384: lea rcx, [rcx + rdx + 4]
13b389: sub rax, rcx
13b38c: movsxd rcx, eax
13b38f: cmp rcx, rax
13b392: sete cl
13b395: movzx ecx, cl
13b398: and dword ptr [rbx + 0x2004], ecx
13b39e: mov dword ptr [rbx + rdx], eax
13b3a1: mov eax, dword ptr [rbx + 0x2000]
13b3a7: add eax, 4
13b3aa: mov dword ptr [rsp + 0xf4], eax
13b3b1: mov dword ptr [rbx + 0x2000], eax
13b3b7: mov rax, qword ptr [rbx + 0x2008]
13b3be: mov qword ptr [rsp + 0xc8], rax
13b3c6: mov eax, 0x34
13b3cb: jmp 0x2b5fcb40e
13b3cd: nop dword ptr [rax]
13b3d0: mov rcx, r12
13b3d3: lea rdx, [rip + 0x156285]   ; 29165f "%2x"
13b3da: add r12, 2
13b3de: lea r8, [rsp + 0x1a0]
13b3e6: call 0x2b60fc6e0   ; fn 26c6e0
13b3eb: movsxd rax, dword ptr [rbx + 0x2000]
13b3f2: mov edx, dword ptr [rsp + 0x1a0]
13b3f9: lea ecx, [rax + 1]
13b3fc: mov dword ptr [rbx + 0x2000], ecx
13b402: mov byte ptr [rbx + rax], dl
13b405: movzx eax, byte ptr [r12]
13b40a: test al, al
13b40c: je 0x2b5fcb420
13b40e: cmp al, 0x20
13b410: jne 0x2b5fcb3d0
13b412: movzx eax, byte ptr [r12 + 1]
13b418: add r12, 1
13b41c: test al, al
13b41e: jne 0x2b5fcb40e
13b420: movsxd rax, dword ptr [rbx + 0x2000]
13b427: lea rcx, [rip - 0x1278ee]   ; 13b40
13b42e: lea r12, [rip + 0x1587d9]   ; 293c0e "FF E0"
13b435: mov qword ptr [rbx + rax], rcx
13b439: mov eax, 0x46
13b43e: add dword ptr [rbx + 0x2000], 8
13b445: jmp 0x2b5fcb48e
13b447: nop word ptr [rax + rax]
13b450: mov rcx, r12
13b453: lea rdx, [rip + 0x156205]   ; 29165f "%2x"
13b45a: add r12, 2
13b45e: lea r8, [rsp + 0x1a0]
13b466: call 0x2b60fc6e0   ; fn 26c6e0
13b46b: movsxd rax, dword ptr [rbx + 0x2000]
13b472: mov edx, dword ptr [rsp + 0x1a0]
13b479: lea ecx, [rax + 1]
13b47c: mov dword ptr [rbx + 0x2000], ecx
13b482: mov byte ptr [rbx + rax], dl
13b485: movzx eax, byte ptr [r12]
13b48a: test al, al
13b48c: je 0x2b5fcb4a0
13b48e: cmp al, 0x20
13b490: jne 0x2b5fcb450
13b492: movzx eax, byte ptr [r12 + 1]
13b498: add r12, 1
13b49c: test al, al
13b49e: jne 0x2b5fcb48e
13b4a0: mov rax, qword ptr [rbx + 0x2008]
13b4a7: lea r12, [rip + 0x179f71]   ; 2b541f "51 48 83 EC 20 8B 09 48 B8"
13b4ae: mov qword ptr [rsp + 0xd0], rax
13b4b6: mov eax, dword ptr [rbx + 0x2000]
13b4bc: mov dword ptr [rsp + 0xdc], eax
13b4c3: mov eax, 0x35
13b4c8: jmp 0x2b5fcb50e
13b4ca: nop word ptr [rax + rax]
13b4d0: mov rcx, r12
13b4d3: lea rdx, [rip + 0x156185]   ; 29165f "%2x"
13b4da: add r12, 2
13b4de: lea r8, [rsp + 0x1a0]
13b4e6: call 0x2b60fc6e0   ; fn 26c6e0
13b4eb: movsxd rax, dword ptr [rbx + 0x2000]
13b4f2: mov edx, dword ptr [rsp + 0x1a0]
13b4f9: lea ecx, [rax + 1]
13b4fc: mov dword ptr [rbx + 0x2000], ecx
13b502: mov byte ptr [rbx + rax], dl
13b505: movzx eax, byte ptr [r12]
13b50a: test al, al
13b50c: je 0x2b5fcb520
13b50e: cmp al, 0x20
13b510: jne 0x2b5fcb4d0
13b512: movzx eax, byte ptr [r12 + 1]
13b518: add r12, 1
13b51c: test al, al
13b51e: jne 0x2b5fcb50e
13b520: movsxd rax, dword ptr [rbx + 0x2000]
13b527: lea rcx, [rip - 0x13550e]   ; 6020
13b52e: lea r12, [rip + 0x179f0b]   ; 2b5440 "FF D0 48 83 C4 20 59 85 C0 74 06 B8 01 00 00 00 C3 48 89 5C 24 08 E9"
13b535: mov qword ptr [rbx + rax], rcx
13b539: mov eax, 0x46
13b53e: add dword ptr [rbx + 0x2000], 8
13b545: jmp 0x2b5fcb58e
13b547: nop word ptr [rax + rax]
13b550: mov rcx, r12
13b553: lea rdx, [rip + 0x156105]   ; 29165f "%2x"
13b55a: add r12, 2
13b55e: lea r8, [rsp + 0x1a0]
13b566: call 0x2b60fc6e0   ; fn 26c6e0
13b56b: movsxd rax, dword ptr [rbx + 0x2000]
13b572: mov edx, dword ptr [rsp + 0x1a0]
13b579: lea ecx, [rax + 1]
13b57c: mov dword ptr [rbx + 0x2000], ecx
13b582: mov byte ptr [rbx + rax], dl
13b585: movzx eax, byte ptr [r12]
13b58a: test al, al
13b58c: je 0x2b5fcb5a0
13b58e: cmp al, 0x20
13b590: jne 0x2b5fcb550
13b592: movzx eax, byte ptr [r12 + 1]
13b598: add r12, 1
13b59c: test al, al
13b59e: jne 0x2b5fcb58e
13b5a0: movsxd rdx, dword ptr [rbx + 0x2000]
13b5a7: mov rax, qword ptr [rbx + 0x2008]
13b5ae: lea r10, [rsi + 0x2773e5]
13b5b5: lea r12, [rip + 0x179ecc]   ; 2b5488 "89 44 24 30 41 8B 56 F8 81 FA FF 01 00 00 75"
13b5bc: mov qword ptr [rsp + 0xe0], r10
13b5c4: lea rcx, [rax + rdx + 4]
13b5c9: mov rax, r10
13b5cc: sub rax, rcx
13b5cf: movsxd rcx, eax
13b5d2: cmp rcx, rax
13b5d5: sete cl
13b5d8: movzx ecx, cl
13b5db: and dword ptr [rbx + 0x2004], ecx
13b5e1: mov dword ptr [rbx + rdx], eax
13b5e4: mov eax, dword ptr [rbx + 0x2000]
13b5ea: add eax, 4
13b5ed: mov dword ptr [rsp + 0xf0], eax
13b5f4: mov dword ptr [rbx + 0x2000], eax
13b5fa: mov rax, qword ptr [rbx + 0x2008]
13b601: mov qword ptr [rsp + 0xe8], rax
13b609: mov eax, 0x38
13b60e: jmp 0x2b5fcb64e
13b610: mov rcx, r12
13b613: lea rdx, [rip + 0x156045]   ; 29165f "%2x"
13b61a: add r12, 2
13b61e: lea r8, [rsp + 0x1a0]
13b626: call 0x2b60fc6e0   ; fn 26c6e0
13b62b: movsxd rax, dword ptr [rbx + 0x2000]
13b632: mov edx, dword ptr [rsp + 0x1a0]
13b639: lea ecx, [rax + 1]
13b63c: mov dword ptr [rbx + 0x2000], ecx
13b642: mov byte ptr [rbx + rax], dl
13b645: movzx eax, byte ptr [r12]
13b64a: test al, al
13b64c: je 0x2b5fcb660
13b64e: cmp al, 0x20
13b650: jne 0x2b5fcb610
13b652: movzx eax, byte ptr [r12 + 1]
13b658: add r12, 1
13b65c: test al, al
13b65e: jne 0x2b5fcb64e
13b660: lea rdx, [rip + 0x155ff8]   ; 29165f "%2x"
13b667: lea rcx, [rip + 0x1758a0]   ; 2b0f0e
13b66e: movsxd r12, dword ptr [rbx + 0x2000]
13b675: lea r8, [rsp + 0x1a0]
13b67d: call 0x2b60fc6e0   ; fn 26c6e0
13b682: movsxd rax, dword ptr [rbx + 0x2000]
13b689: mov qword ptr [rsp + 0x70], rsi
13b68e: add r12, rbx
13b691: mov edx, dword ptr [rsp + 0x1a0]
13b698: mov rsi, rbx
13b69b: lea ecx, [rax + 1]
13b69e: mov dword ptr [rbx + 0x2000], ecx
13b6a4: mov byte ptr [rbx + rax], dl
13b6a7: mov eax, 0x35
13b6ac: lea rbx, [rip + 0x179e05]   ; 2b54b8 "50 51 41 50 41 51 41 52 41 53 48 83 EC 20 48 8B 8C 24 E8 00 00 00 41 8B D0 4C 8B C3 48 B8"
13b6b3: jmp 0x2b5fcb6f4
13b6b5: nop dword ptr [rax]
13b6b8: mov rcx, rbx
13b6bb: lea rdx, [rip + 0x155f9d]   ; 29165f "%2x"
13b6c2: add rbx, 2
13b6c6: lea r8, [rsp + 0x1a0]
13b6ce: call 0x2b60fc6e0   ; fn 26c6e0
13b6d3: movsxd rax, dword ptr [rsi + 0x2000]
13b6da: mov edx, dword ptr [rsp + 0x1a0]
13b6e1: lea ecx, [rax + 1]
13b6e4: mov dword ptr [rsi + 0x2000], ecx
13b6ea: mov byte ptr [rsi + rax], dl
13b6ed: movzx eax, byte ptr [rbx]
13b6f0: test al, al
13b6f2: je 0x2b5fcb704
13b6f4: cmp al, 0x20
13b6f6: jne 0x2b5fcb6b8
13b6f8: movzx eax, byte ptr [rbx + 1]
13b6fc: add rbx, 1
13b700: test al, al
13b702: jne 0x2b5fcb6f4
13b704: movsxd rax, dword ptr [rsi + 0x2000]
13b70b: lea rcx, [rip - 0xe3532]   ; 581e0
13b712: lea rbx, [rip + 0x179dff]   ; 2b5518 "FF D0 48 83 C4 20 8B D0 41 5B 41 5A 41 59 41 58 59 58"
13b719: mov qword ptr [rsi + rax], rcx
13b71d: mov eax, 0x46
13b722: add dword ptr [rsi + 0x2000], 8
13b729: jmp 0x2b5fcb76c
13b72b: nop dword ptr [rax + rax]
13b730: mov rcx, rbx
13b733: lea rdx, [rip + 0x155f25]   ; 29165f "%2x"
13b73a: add rbx, 2
13b73e: lea r8, [rsp + 0x1a0]
13b746: call 0x2b60fc6e0   ; fn 26c6e0
13b74b: movsxd rax, dword ptr [rsi + 0x2000]
13b752: mov edx, dword ptr [rsp + 0x1a0]
13b759: lea ecx, [rax + 1]
13b75c: mov dword ptr [rsi + 0x2000], ecx
13b762: mov byte ptr [rsi + rax], dl
13b765: movzx eax, byte ptr [rbx]
13b768: test al, al
13b76a: je 0x2b5fcb77c
13b76c: cmp al, 0x20
13b76e: jne 0x2b5fcb730
13b770: movzx eax, byte ptr [rbx + 1]
13b774: add rbx, 1
13b778: test al, al
13b77a: jne 0x2b5fcb76c
13b77c: mov rbx, rsi
13b77f: lea rdx, [r12 + 1]
13b784: lea rcx, [rip + 0x16a0cf]   ; 2a585a
13b78b: mov rsi, qword ptr [rsp + 0x70]
13b790: movsxd rax, dword ptr [rbx + 0x2000]
13b797: lea r8, [rsp + 0x1a0]
13b79f: add rax, rbx
13b7a2: sub rax, rdx
13b7a5: lea rdx, [rip + 0x155eb3]   ; 29165f "%2x"
13b7ac: mov byte ptr [r12], al
13b7b0: lea r12, [rip + 0x179d99]   ; 2b5550 "41 0F BA F0 1F 50 51 52 41 51 41 52 41 53 44 89 C1"
13b7b7: call 0x2b60fc6e0   ; fn 26c6e0
13b7bc: movsxd rdx, dword ptr [rbx + 0x2000]
13b7c3: mov ecx, dword ptr [rsp + 0x1a0]
13b7ca: lea eax, [rdx + 1]
13b7cd: mov dword ptr [rbx + 0x2000], eax
13b7d3: cdqe 
13b7d5: mov byte ptr [rbx + rdx], cl
13b7d8: mov rcx, qword ptr [rbx + 0x2008]
13b7df: lea rdx, [rsi + 0x137a7b]
13b7e6: lea rcx, [rcx + rax + 4]
13b7eb: sub rdx, rcx
13b7ee: movsxd rcx, edx
13b7f1: cmp rcx, rdx
13b7f4: sete cl
13b7f7: movzx ecx, cl
13b7fa: and dword ptr [rbx + 0x2004], ecx
13b800: mov dword ptr [rbx + rax], edx
13b803: mov eax, dword ptr [rbx + 0x2000]
13b809: add eax, 4
13b80c: mov dword ptr [rbx + 0x2000], eax
13b812: mov dword ptr [rsp + 0x80], eax
13b819: mov rax, qword ptr [rbx + 0x2008]
13b820: mov qword ptr [rsp + 0x78], rax
13b825: movsxd rax, dword ptr [rsi + 0xe99c8]
13b82c: lea rax, [rsi + rax + 0xe99cc]
13b834: mov qword ptr [rsp + 0x70], rax
13b839: mov eax, 0x34
13b83e: jmp 0x2b5fcb87e
13b840: mov rcx, r12
13b843: lea rdx, [rip + 0x155e15]   ; 29165f "%2x"
13b84a: add r12, 2
13b84e: lea r8, [rsp + 0x1a0]
13b856: call 0x2b60fc6e0   ; fn 26c6e0
13b85b: movsxd rax, dword ptr [rbx + 0x2000]
13b862: mov edx, dword ptr [rsp + 0x1a0]
13b869: lea ecx, [rax + 1]
13b86c: mov dword ptr [rbx + 0x2000], ecx
13b872: mov byte ptr [rbx + rax], dl
13b875: movzx eax, byte ptr [r12]
13b87a: test al, al
13b87c: je 0x2b5fcb890
13b87e: cmp al, 0x20
13b880: jne 0x2b5fcb840
13b882: movzx eax, byte ptr [r12 + 1]
13b888: add r12, 1
13b88c: test al, al
13b88e: jne 0x2b5fcb87e
13b890: lea rdx, [rip - 0x135897]   ; 6000
13b897: mov rcx, rbx
13b89a: lea r12, [rip + 0x179ce7]   ; 2b5588 "41 89 C0 41 5B 41 5A 41 59 5A 59 58 49 BA"
13b8a1: call 0x2b5f17450   ; fn 87450
13b8a6: mov eax, 0x34
13b8ab: jmp 0x2b5fcb8ee
13b8ad: nop dword ptr [rax]
13b8b0: mov rcx, r12
13b8b3: lea rdx, [rip + 0x155da5]   ; 29165f "%2x"
13b8ba: add r12, 2
13b8be: lea r8, [rsp + 0x1a0]
13b8c6: call 0x2b60fc6e0   ; fn 26c6e0
13b8cb: movsxd rax, dword ptr [rbx + 0x2000]
13b8d2: mov edx, dword ptr [rsp + 0x1a0]
13b8d9: lea ecx, [rax + 1]
13b8dc: mov dword ptr [rbx + 0x2000], ecx
13b8e2: mov byte ptr [rbx + rax], dl
13b8e5: movzx eax, byte ptr [r12]
13b8ea: test al, al
13b8ec: je 0x2b5fcb900
13b8ee: cmp al, 0x20
13b8f0: jne 0x2b5fcb8b0
13b8f2: movzx eax, byte ptr [r12 + 1]
13b8f8: add r12, 1
13b8fc: test al, al
13b8fe: jne 0x2b5fcb8ee
13b900: movsxd rax, dword ptr [rbx + 0x2000]
13b907: mov rcx, qword ptr [rsp + 0x70]
13b90c: lea r12, [rip + 0x179c9f]   ; 2b55b2 "4D 8B 12 E9"
13b913: mov qword ptr [rbx + rax], rcx
13b917: mov eax, 0x34
13b91c: add dword ptr [rbx + 0x2000], 8
13b923: jmp 0x2b5fcb966
13b925: nop dword ptr [rax]
13b928: mov rcx, r12
13b92b: lea rdx, [rip + 0x155d2d]   ; 29165f "%2x"
13b932: add r12, 2
13b936: lea r8, [rsp + 0x1a0]
13b93e: call 0x2b60fc6e0   ; fn 26c6e0
13b943: movsxd rax, dword ptr [rbx + 0x2000]
13b94a: mov edx, dword ptr [rsp + 0x1a0]
13b951: lea ecx, [rax + 1]
13b954: mov dword ptr [rbx + 0x2000], ecx
13b95a: mov byte ptr [rbx + rax], dl
13b95d: movzx eax, byte ptr [r12]
13b962: test al, al
13b964: je 0x2b5fcb978
13b966: cmp al, 0x20
13b968: jne 0x2b5fcb928
13b96a: movzx eax, byte ptr [r12 + 1]
13b970: add r12, 1
13b974: test al, al
13b976: jne 0x2b5fcb966
13b978: movsxd rdx, dword ptr [rbx + 0x2000]
13b97f: mov rcx, qword ptr [rbx + 0x2008]
13b986: lea rax, [rsi + 0xe99cc]
13b98d: pxor xmm0, xmm0
13b991: lea rcx, [rcx + rdx + 4]
13b996: sub rax, rcx
13b999: movsxd rcx, eax
13b99c: cmp rcx, rax
13b99f: sete cl
13b9a2: movzx ecx, cl
13b9a5: and dword ptr [rbx + 0x2004], ecx
13b9ab: mov dword ptr [rbx + rdx], eax
13b9ae: mov eax, dword ptr [rbx + 0x2000]
13b9b4: add eax, 4
13b9b7: mov dword ptr [rbx + 0x2000], eax
13b9bd: movaps xmmword ptr [rsp + 0x160], xmm0
13b9c5: movaps xmmword ptr [rsp + 0x170], xmm0
13b9cd: movaps xmmword ptr [rsp + 0x180], xmm0
13b9d5: movaps xmmword ptr [rsp + 0x190], xmm0
13b9dd: cmp r14d, 0xa
13b9e1: je 0x2b5fcc04a
13b9e7: mov rcx, qword ptr [rsp + 0x50]
13b9ec: mov qword ptr [rsp + 0x1a0], 0
13b9f8: mov qword ptr [rsp + 0x1c0], 0
13ba04: mov qword ptr [rsp + 0x1a8], rcx
13ba0c: mov rcx, qword ptr [rsp + 0x58]
13ba11: mov qword ptr [rsp + 0x1d0], 0
13ba1d: mov qword ptr [rsp + 0x1b0], rcx
13ba25: mov rcx, qword ptr [rsp + 0xa0]
13ba2d: mov qword ptr [rsp + 0x1b8], rcx
13ba35: mov rcx, qword ptr [rsp + 0x60]
13ba3a: mov qword ptr [rsp + 0x1c8], rcx
13ba42: mov rcx, qword ptr [rsp + 0x68]
13ba47: mov qword ptr [rsp + 0x1d8], rcx
13ba4f: test al, 0xf
13ba51: je 0x2b5fcba74
13ba53: movsxd rdx, eax
13ba56: lea ecx, [rax + 1]
13ba59: add rdx, rbx
13ba5c: sub ecx, edx
13ba5e: nop 
13ba60: lea eax, [rcx + rdx]
13ba63: mov byte ptr [rdx], 0xcc
13ba66: add rdx, 1
13ba6a: test al, 0xf
13ba6c: jne 0x2b5fcba60
13ba6e: mov dword ptr [rbx + 0x2000], eax
13ba74: lea rcx, [rip + 0x18d045]   ; 2c8ac0
13ba7b: lea rdx, [rsi + 0x20]
13ba7f: mov dword ptr [rsp + 0x58], r15d
13ba84: lea r9, [rsp + 0x110]
13ba8c: mov qword ptr [rsp + 0x50], rdx
13ba91: lea r11, [rsp + 0x1a0]
13ba99: mov qword ptr [rsp + 0x60], r9
13ba9e: lea r12, [rsp + 0x160]
13baa6: mov r10, r9
13baa9: lea r13, [rsp + 0x130]
13bab1: mov qword ptr [rsp + 0x68], rbp
13bab6: mov qword ptr [rsp + 0x40], rcx
13babb: nop dword ptr [rax + rax]
13bac0: mov rdx, qword ptr [rbx + 0x2008]
13bac7: mov rcx, qword ptr [rsp + 0x40]
13bacc: cdqe 
13bace: mov r8d, dword ptr [rcx + 0x14]
13bad2: add rdx, rax
13bad5: sub rdx, rsi
13bad8: mov dword ptr [r10], edx
13badb: lea rdx, [rsi + r8]
13badf: add r8, qword ptr [rsp + 0x50]
13bae4: jmp 0x2b5fcbb02
13bae6: nop dword ptr [rax]
13baea: nop word ptr cs:[rax + rax]
13baf5: nop word ptr cs:[rax + rax]
13bb00: cdqe 
13bb02: mov ebp, dword ptr [rdx]
13bb04: add rdx, 4
13bb08: mov dword ptr [rbx + rax], ebp
13bb0b: mov eax, dword ptr [rbx + 0x2000]
13bb11: add eax, 4
13bb14: mov dword ptr [rbx + 0x2000], eax
13bb1a: cmp rdx, r8
13bb1d: jne 0x2b5fcbb00
13bb1f: cmp r14d, 8
13bb23: jle 0x2b5fcbbab
13bb29: mov rcx, qword ptr [rsp + 0x40]
13bb2e: movsxd rbp, dword ptr [rcx + 0x1c]
13bb32: mov r15, rbp
13bb35: add rbp, rsi
13bb38: mov rdx, rbp
13bb3b: test r15d, r15d
13bb3e: jne 0x2b5fcbb43
13bb40: mov rdx, qword ptr [r11]
13bb43: mov r8d, 8
13bb49: mov rcx, rsi
13bb4c: nop dword ptr [rax]
13bb50: mov r9, rdx
13bb53: cdqe 
13bb55: sub r9, rcx
13bb58: lea rsi, [r9 - 1]
13bb5c: cmp rsi, 0x7ffffffd
13bb63: setbe sil
13bb67: test rdx, rdx
13bb6a: setne dl
13bb6d: add r8d, 1
13bb71: movzx edx, dl
13bb74: and edx, esi
13bb76: and dword ptr [rbx + 0x2004], edx
13bb7c: mov dword ptr [rbx + rax], r9d
13bb80: mov eax, dword ptr [rbx + 0x2000]
13bb86: add eax, 4
13bb89: mov dword ptr [rbx + 0x2000], eax
13bb8f: cmp r8d, r14d
13bb92: je 0x2b5fcbba8
13bb94: mov rdx, rbp
13bb97: test r15d, r15d
13bb9a: jne 0x2b5fcbb50
13bb9c: mov rdx, qword ptr [r12]
13bba0: jmp 0x2b5fcbb50
13bba2: nop word ptr [rax + rax]
13bba8: mov rsi, rcx
13bbab: add r10, 4
13bbaf: add qword ptr [rsp + 0x40], 0x20
13bbb5: add r11, 8
13bbb9: add r12, 8
13bbbd: cmp r10, r13
13bbc0: jne 0x2b5fcbac0
13bbc6: mov r10d, dword ptr [rbx + 0x2004]
13bbcd: mov r15d, dword ptr [rsp + 0x58]
13bbd2: mov r9, qword ptr [rsp + 0x60]
13bbd7: mov rbp, qword ptr [rsp + 0x68]
13bbdc: test r10d, r10d
13bbdf: je 0x2b5fcc006
13bbe5: mov rdx, qword ptr [rbx + 0x2008]
13bbec: movsxd r12, eax
13bbef: add rdx, r12
13bbf2: sub rdx, rsi
13bbf5: sub rdx, 1
13bbf9: cmp rdx, 0x7ffffffd
13bc00: ja 0x2b5fcc006
13bc06: cmp eax, 0x2000
13bc0b: jg 0x2b5fcc006
13bc11: movsxd rax, dword ptr [rsp + 0xfc]
13bc19: mov rcx, qword ptr [rsp + 0xb8]
13bc21: mov r8, r12
13bc24: mov rdx, rbx
13bc27: mov qword ptr [rsp + 0xa8], r9
13bc2f: add rcx, rax
13bc32: movsxd rax, dword ptr [rsp + 0xf8]
13bc3a: mov qword ptr [rsp + 0x58], rcx
13bc3f: mov rcx, qword ptr [rsp + 0xc0]
13bc47: add rcx, rax
13bc4a: movsxd rax, dword ptr [rsp + 0xf4]
13bc52: mov qword ptr [rsp + 0x60], rcx
13bc57: mov rcx, qword ptr [rsp + 0xc8]
13bc5f: add rcx, rax
13bc62: movsxd rax, dword ptr [rsp + 0xdc]
13bc6a: mov qword ptr [rsp + 0x68], rcx
13bc6f: mov rcx, qword ptr [rsp + 0xd0]
13bc77: add rcx, rax
13bc7a: movsxd rax, dword ptr [rsp + 0xf0]
13bc82: mov qword ptr [rsp + 0x70], rcx
13bc87: mov rcx, qword ptr [rsp + 0xe8]
13bc8f: add rcx, rax
13bc92: movsxd rax, dword ptr [rsp + 0x80]
13bc9a: mov qword ptr [rsp + 0xa0], rcx
13bca2: mov rcx, qword ptr [rsp + 0x78]
13bca7: add rcx, rax
13bcaa: mov qword ptr [rsp + 0x78], rcx
13bcaf: mov rcx, qword ptr [rsp + 0x48]
13bcb4: call 0x2b60fca40   ; fn 26ca40
13bcb9: mov rax, qword ptr [rip + 0x123a9b0]   ; 1376670
13bcc0: mov qword ptr [rsp + 0x50], rax
13bcc5: call rax
13bcc7: mov r8, r12
13bcca: mov rdx, qword ptr [rsp + 0x48]
13bccf: mov rcx, rax
13bcd2: mov rax, qword ptr [rip + 0x123a987]   ; 1376660
13bcd9: mov qword ptr [rsp + 0x40], rax
13bcde: call rax
13bce0: mov r12, qword ptr [rsp + 0xa8]
13bce8: nop dword ptr [rax + rax]
13bcf0: mov eax, dword ptr [rbp + 4]
13bcf3: mov ecx, dword ptr [rbp]
13bcf6: mov r8d, 4
13bcfc: mov rdx, r13
13bcff: add rbp, 8
13bd03: add eax, 0x4c28
13bd08: add rcx, rsi
13bd0b: mov dword ptr [rsp + 0x130], eax
13bd12: call 0x2b5ea4f70   ; fn 14f70
13bd17: cmp rdi, rbp
13bd1a: jne 0x2b5fcbcf0
13bd1c: lea eax, [r14 + r14*4]
13bd20: mov rdx, r13
13bd23: mov qword ptr [rsp + 0x48], r12
13bd28: lea edi, [r14 - 1]
13bd2c: lea eax, [rax*8 + 0x8fb8]
13bd33: lea rcx, [rsi + 0x373cef]
13bd3a: mov r8d, 4
13bd40: mov dword ptr [rsp + 0x130], eax
13bd47: call 0x2b5ea4f70   ; fn 14f70
13bd4c: lea rcx, [rsi + 0x36df79]
13bd53: mov rdx, r13
13bd56: mov r8d, 4
13bd5c: mov dword ptr [rsp + 0x130], r14d
13bd64: call 0x2b5ea4f70   ; fn 14f70
13bd69: lea rcx, [rsi + 0x36eec7]
13bd70: mov r8d, 4
13bd76: mov rdx, r13
13bd79: call 0x2b5ea4f70   ; fn 14f70
13bd7e: lea rcx, [rsi + 0x1c7d67]
13bd85: mov r8d, 1
13bd8b: lea rdx, [rsp + 0x108]
13bd93: mov byte ptr [rsp + 0x108], r14b
13bd9b: mov byte ptr [rsp + 0x130], 8
13bda3: call 0x2b5ea4f70   ; fn 14f70
13bda8: lea rcx, [rsi + 0x1c7f99]
13bdaf: mov r8d, 1
13bdb5: lea rdx, [rsp + 0x108]
13bdbd: call 0x2b5ea4f70   ; fn 14f70
13bdc2: lea rcx, [rsi + 0x1c94e0]
13bdc9: mov r8d, 1
13bdcf: mov rdx, r13
13bdd2: call 0x2b5ea4f70   ; fn 14f70
13bdd7: mov rbp, qword ptr [rsp + 0x90]
13bddf: mov r12, qword ptr [rsp + 0x48]
13bde4: nop 
13bde5: nop word ptr cs:[rax + rax]
13bdf0: mov ecx, dword ptr [rbp + 0x10]
13bdf3: mov rdx, r12
13bdf6: mov r8d, 4
13bdfc: add rbp, 0x20
13be00: mov byte ptr [rsp + 0x130], dil
13be08: add r12, 4
13be0c: add rcx, rsi
13be0f: call 0x2b5ea4f70   ; fn 14f70
13be14: mov ecx, dword ptr [rbp - 0x14]
13be17: mov r8d, 1
13be1d: mov rdx, r13
13be20: add rcx, rsi
13be23: call 0x2b5ea4f70   ; fn 14f70
13be28: lea rax, [rip + 0x18cd91]   ; 2c8bc0
13be2f: cmp rbp, rax
13be32: jne 0x2b5fcbdf0
13be34: mov eax, 0x90909090
13be39: lea rdx, [rsi + 0x1cae1b]
13be40: lea rcx, [rsi + 0x1cae16]
13be47: mov r8d, 0x19
13be4d: movd xmm0, eax
13be51: mov rax, qword ptr [rsp + 0x58]
13be56: mov byte ptr [rsp + 0x130], 0xe9
13be5e: pshufd xmm6, xmm0, 0
13be63: pshufd xmm0, xmm0, 0
13be68: movups xmmword ptr [rsp + 0x135], xmm0
13be70: sub rax, rdx
13be73: mov rdx, r13
13be76: movups xmmword ptr [rsp + 0x140], xmm0
13be7e: mov dword ptr [rsp + 0x131], eax
13be85: call 0x2b5ea4f70   ; fn 14f70
13be8a: mov rax, qword ptr [rsp + 0x60]
13be8f: movdqa xmm0, xmmword ptr [rip + 0x1dbe99]   ; 317d30
13be97: lea rdx, [rsi + 0x1cc0f1]
13be9e: lea rcx, [rsi + 0x1cc0ec]
13bea5: mov r8d, 0x1a
13beab: mov byte ptr [rsp + 0x130], 0xe9
13beb3: sub rax, rdx
13beb6: mov rdx, r13
13beb9: movups xmmword ptr [rsp + 0x135], xmm0
13bec1: mov dword ptr [rsp + 0x131], eax
13bec8: movups xmmword ptr [rsp + 0x140], xmm0
13bed0: call 0x2b5ea4f70   ; fn 14f70
13bed5: mov rax, qword ptr [rsp + 0x68]
13beda: lea rdx, [rsi + 0x1cda63]
13bee1: lea rcx, [rsi + 0x1cda5e]
13bee8: mov r8d, 5
13beee: mov dword ptr [rsp + 0x130], 0xe8
13bef9: sub rax, rdx
13befc: mov rdx, r13
13beff: mov dword ptr [rsp + 0x131], eax
13bf06: call 0x2b5ea4f70   ; fn 14f70
13bf0b: movdqa xmm0, xmmword ptr [rip + 0x1dbe1d]   ; 317d30
13bf13: mov rax, qword ptr [rsp + 0x70]
13bf18: lea rcx, [rsi + 0x2773e0]
13bf1f: sub rax, qword ptr [rsp + 0xe0]
13bf27: mov r8d, 5
13bf2d: mov rdx, r13
13bf30: mov byte ptr [rsp + 0x130], 0xe9
13bf38: movups xmmword ptr [rsp + 0x135], xmm0
13bf40: mov dword ptr [rsp + 0x131], eax
13bf47: movups xmmword ptr [rsp + 0x140], xmm0
13bf4f: call 0x2b5ea4f70   ; fn 14f70
13bf54: test r15d, r15d
13bf57: je 0x2b5fcc1f0
13bf5d: mov rcx, rsi
13bf60: call 0x2b5ea4ef0   ; fn 14ef0
13bf65: mov qword ptr [rsp + 0x48], rax
13bf6a: mov r15, rax
13bf6d: test rax, rax
13bf70: je 0x2b5fcc1f0
13bf76: mov edx, 0x2010
13bf7b: mov ecx, 1
13bf80: lea rbp, [rip + 0x1796e1]   ; 2b5668 "C7 44 24 28 08 00 00 00 41 83 BC 24 80 43 00 00 01 75 08 C7 44 24 28 09 00 00 00 E9"
13bf87: call 0x2b60fca80   ; fn 26ca80
13bf8c: mov dword ptr [rax + 0x2004], 1
13bf96: mov rdi, rax
13bf99: mov qword ptr [rax + 0x2008], r15
13bfa0: mov eax, dword ptr [rax + 0x2000]
13bfa6: mov dword ptr [rsp + 0x58], eax
13bfaa: mov eax, 0x43
13bfaf: cmp r14d, 0xa
13bfb3: jne 0x2b5fcbffc
13bfb5: jmp 0x2b5fcd6a1
13bfba: nop word ptr [rax + rax]
13bfc0: mov rcx, rbp
13bfc3: lea rdx, [rip + 0x155695]   ; 29165f "%2x"
13bfca: mov r8, r13
13bfcd: add rbp, 2
13bfd1: call 0x2b60fc6e0   ; fn 26c6e0
13bfd6: movsxd rax, dword ptr [rdi + 0x2000]
13bfdd: mov edx, dword ptr [rsp + 0x130]
13bfe4: lea ecx, [rax + 1]
13bfe7: mov dword ptr [rdi + 0x2000], ecx
13bfed: mov byte ptr [rdi + rax], dl
13bff0: movzx eax, byte ptr [rbp]
13bff4: test al, al
13bff6: je 0x2b5fccc47
13bffc: cmp al, 0x20
13bffe: jne 0x2b5fcbfc0
13c000: add rbp, 1
13c004: jmp 0x2b5fcbff0
13c006: lea rcx, [rip + 0x179eb2]   ; 2b5ebf "[EgAlt] stub build failed"
13c00d: call 0x2b5e91540   ; fn 1540
13c012: mov rcx, rbx
13c015: call 0x2b60fca88   ; fn 26ca88
13c01a: mov rcx, qword ptr [rsp + 0x48]
13c01f: mov r8d, 0x8000
13c025: xor edx, edx
13c027: call qword ptr [rip + 0x123a803]   ; 1376830
13c02d: nop 
13c02e: movaps xmm6, xmmword ptr [rsp + 0x2f0]
13c036: add rsp, 0x308
13c03d: pop rbx
13c03e: pop rsi
13c03f: pop rdi
13c040: pop rbp
13c041: pop r12
13c043: pop r13
13c045: pop r14
13c047: pop r15
13c049: ret 
13c04a: lea rdx, [rip + 0x15560e]   ; 29165f "%2x"
13c051: lea r8, [rsp + 0x1a0]
13c059: cdqe 
13c05b: add rax, qword ptr [rbx + 0x2008]
13c062: lea rcx, [rip + 0x179e50]   ; 2b5eb9
13c069: mov qword ptr [rsp + 0x168], rax
13c071: lea r12, [rip + 0x17930b]   ; 2b5383 "48 8B CB 41 8B D0"
13c078: call 0x2b60fc6e0   ; fn 26c6e0
13c07d: movsxd rdx, dword ptr [rbx + 0x2000]
13c084: mov ecx, dword ptr [rsp + 0x1a0]
13c08b: lea r8, [rsp + 0x1a0]
13c093: lea eax, [rdx + 1]
13c096: mov dword ptr [rbx + 0x2000], eax
13c09c: cdqe 
13c09e: mov byte ptr [rbx + rdx], cl
13c0a1: lea rdx, [rip + 0x1555b7]   ; 29165f "%2x"
13c0a8: lea rcx, [rip + 0x179e0d]   ; 2b5ebc
13c0af: mov dword ptr [rbx + rax], 0x180
13c0b6: add dword ptr [rbx + 0x2000], 4
13c0bd: call 0x2b60fc6e0   ; fn 26c6e0
13c0c2: movsxd rdx, dword ptr [rbx + 0x2000]
13c0c9: mov ecx, dword ptr [rsp + 0x1a0]
13c0d0: lea eax, [rdx + 1]
13c0d3: mov dword ptr [rbx + 0x2000], eax
13c0d9: cdqe 
13c0db: mov byte ptr [rbx + rdx], cl
13c0de: add rax, qword ptr [rbx + 0x2008]
13c0e5: mov qword ptr [rsp + 0x170], rax
13c0ed: mov eax, 0x34
13c0f2: jmp 0x2b5fcc136
13c0f4: mov rcx, r12
13c0f7: lea rdx, [rip + 0x155561]   ; 29165f "%2x"
13c0fe: add r12, 2
13c102: lea r8, [rsp + 0x1a0]
13c10a: call 0x2b60fc6e0   ; fn 26c6e0
13c10f: movsxd rax, dword ptr [rbx + 0x2000]
13c116: mov edx, dword ptr [rsp + 0x1a0]
13c11d: lea ecx, [rax + 1]
13c120: mov dword ptr [rbx + 0x2000], ecx
13c126: mov byte ptr [rbx + rax], dl
13c129: movzx eax, byte ptr [r12]
13c12e: test al, al
13c130: je 0x2b5fcc446
13c136: cmp al, 0x20
13c138: jne 0x2b5fcc0f4
13c13a: add r12, 1
13c13e: jmp 0x2b5fcc129
13c140: lea rdi, [rsp + 0x1e0]
13c148: lea r9, [rip + 0x10308f1]   ; 116ca40
13c14f: mov edx, 0x104
13c154: mov rcx, rax
13c157: mov qword ptr [rsp + 0x20], rdi
13c15c: lea r8, [rip + 0x1569bd]   ; 292b20 "%s\%s"
13c163: call 0x2b60fc750   ; fn 26c750
13c168: jmp 0x2b5fca53f
13c16d: mov edx, 0x1c94c8
13c172: lea r8, [rip + 0x179b8f]   ; 2b5d08 "C7 44 24 28 08 00 00 00 33 C0 41 83 BC 24 80 43 00 00 01 0F 94 C0 83 C0 07 89 44 24 20"
13c179: lea rcx, [rip + 0x179bdf]   ; 2b5d5f "tabcount"
13c180: call 0x2b5eb9750   ; fn 29750
13c185: lea rdx, [rip + 0x179187]   ; 2b5313 "tab count site differs"
13c18c: test eax, eax
13c18e: je 0x2b5fcab50
13c194: mov edx, 0x1cd810
13c199: lea r8, [rip + 0x179bc8]   ; 2b5d68 "44 89 7D 80 41 83 FF 02 72 11 41 83 BD 04 43 00 00 02 75 07 41 8D 47 01 89 45 80"
13c1a0: lea rcx, [rip + 0x179c12]   ; 2b5db9 "labelrow"
13c1a7: call 0x2b5eb9750   ; fn 29750
13c1ac: lea rdx, [rip + 0x179177]   ; 2b532a "tab label index site differs"
13c1b3: test eax, eax
13c1b5: je 0x2b5fcab50
13c1bb: lea r8, [rip + 0x179c06]   ; 2b5dc8 "8B 91 A8 8F 00 00 33 C0 83 FA 02 7C 11 83 B9 80 43 00 00 02 41 B8 01 00 00 00 41 0F 44 C0 "
13c1c2: mov edx, 0x1c8d50
13c1c7: lea rcx, [rip + 0x179c5d]   ; 2b5e2b "catfn"
13c1ce: call 0x2b5eb9750   ; fn 29750
13c1d3: test eax, eax
13c1d5: je 0x2b5fcd855
13c1db: mov dword ptr [rip + 0x5fa323], 0xa   ; 736508
13c1e5: mov r14d, 0xa
13c1eb: jmp 0x2b5fcab63
13c1f0: lea rcx, [rip + 0x179d31]   ; 2b5f28 "[EgAlt] tab layout hooks: NOT installed"
13c1f7: call 0x2b5e91540   ; fn 1540
13c1fc: lea rax, [rip + 0x18c85d]   ; 2c8a60
13c203: mov ecx, dword ptr [rsp + 0xd8]
13c20a: mov dword ptr [rip + 0x5fc158], 0   ; 73836c
13c214: lea r8, [rax + 0xc]
13c218: mov edx, dword ptr [rax]
13c21a: cmp byte ptr [rsi + rdx], 0xe8
13c21e: je 0x2b5fcc29a
13c220: xor ecx, ecx
13c222: add rax, 4
13c226: cmp r8, rax
13c229: jne 0x2b5fcc218
13c22b: lea rdx, [rip + 0x17913f]   ; 2b5371 "site check failed"
13c232: test ecx, ecx
13c234: jne 0x2b5fcc9bf
13c23a: lea rcx, [rip + 0x179d3f]   ; 2b5f80 "[EgAlt] crest face-art hooks: NOT installed (%s)"
13c241: call 0x2b5e91540   ; fn 1540
13c246: lea r12, [rip + 0x18c7b3]   ; 2c8a00
13c24d: mov r8d, dword ptr [rsp + 0xd8]
13c255: lea rcx, [r12 + 0x60]
13c25a: mov rax, r12
13c25d: jmp 0x2b5fcc26b
13c25f: xor r8d, r8d
13c262: add rax, 0x10
13c266: cmp rcx, rax
13c269: je 0x2b5fcc2b6
13c26b: mov edx, dword ptr [rax]
13c26d: cmp byte ptr [rsi + rdx], 0xe8
13c271: jne 0x2b5fcc25f
13c273: movsxd r9, dword ptr [rsi + rdx + 1]
13c278: lea r9, [rdx + r9 + 5]
13c27d: mov edx, dword ptr [rax + 4]
13c280: cmp r9, rdx
13c283: sete dl
13c286: movzx edx, dl
13c289: and r8d, edx
13c28c: jmp 0x2b5fcc262
13c28e: lea rdx, [rip + 0x1790cf]   ; 2b5364 "no stub page"
13c295: jmp 0x2b5fcaa96
13c29a: movsxd r9, dword ptr [rsi + rdx + 1]
13c29f: add rdx, r9
13c2a2: cmp rdx, 0x2768bb
13c2a9: sete dl
13c2ac: movzx edx, dl
13c2af: and ecx, edx
13c2b1: jmp 0x2b5fcc222
13c2b6: mov dword ptr [rsp + 0xd8], r8d
13c2be: cmp dword ptr [rsi + 0x19b3eb], 0xa88f8b48
13c2c8: je 0x2b5fcc8b8
13c2ce: lea rdx, [rip + 0x17909c]   ; 2b5371 "site check failed"
13c2d5: lea rcx, [rip + 0x179d44]   ; 2b6020 "[EgAlt] crest ui-view art hooks: NOT installed (%s)"
13c2dc: call 0x2b5e91540   ; fn 1540
13c2e1: cmp byte ptr [rsi + 0x19ad80], 0xe8
13c2e8: je 0x2b5fcc846
13c2ee: xor ecx, ecx
13c2f0: lea rbp, [rip + 0x18c6c9]   ; 2c89c0
13c2f7: lea r8, [rbp + 0x28]
13c2fb: mov rax, rbp
13c2fe: mov edx, dword ptr [rax]
13c300: cmp byte ptr [rsi + rdx], 0xe8
13c304: je 0x2b5fcc429
13c30a: xor ecx, ecx
13c30c: add rax, 8
13c310: cmp rax, r8
13c313: jne 0x2b5fcc2fe
13c315: lea rdx, [rip + 0x179055]   ; 2b5371 "site check failed"
13c31c: test ecx, ecx
13c31e: jne 0x2b5fccba5
13c324: lea rcx, [rip + 0x179dad]   ; 2b60d8 "[EgAlt] crest CARD DATA art hook: NOT installed (%s)"
13c32b: call 0x2b5e91540   ; fn 1540
13c330: mov rax, qword ptr [rsp + 0xa0]
13c338: lea rdx, [rsi + 0x137a78]
13c33f: lea rcx, [rsi + 0x137a73]
13c346: mov r8d, 8
13c34c: movups xmmword ptr [rsp + 0x135], xmm6
13c354: sub rax, rdx
13c357: mov rdx, r13
13c35a: mov byte ptr [rsp + 0x130], 0xe9
13c362: mov dword ptr [rsp + 0x131], eax
13c369: movups xmmword ptr [rsp + 0x140], xmm6
13c371: call 0x2b5ea4f70   ; fn 14f70
13c376: mov rax, qword ptr [rsp + 0x78]
13c37b: movdqa xmm0, xmmword ptr [rip + 0x1db9ad]   ; 317d30
13c383: lea rdx, [rsi + 0xe99c5]
13c38a: lea rcx, [rsi + 0xe99c0]
13c391: mov r8d, 0xc
13c397: mov byte ptr [rsp + 0x130], 0xe9
13c39f: sub rax, rdx
13c3a2: mov rdx, r13
13c3a5: movups xmmword ptr [rsp + 0x135], xmm0
13c3ad: mov dword ptr [rsp + 0x131], eax
13c3b4: movups xmmword ptr [rsp + 0x140], xmm0
13c3bc: call 0x2b5ea4f70   ; fn 14f70
13c3c1: mov rcx, rbx
13c3c4: call 0x2b60fca88   ; fn 26ca88
13c3c9: cmp r14d, 0xa
13c3cd: lea rdx, [rip + 0x1795f4]   ; 2b59c8 "Tokens tab on (10 categories, Standard decks)"
13c3d4: lea rax, [rip + 0x17961b]   ; 2b59f6 "9 categories"
13c3db: cmove rax, rdx
13c3df: mov edx, dword ptr [rip + 0x5fa11f]   ; 736504
13c3e5: mov r9d, 0x34
13c3eb: lea r8, [rip + 0x14228f]   ; 27e681 "off"
13c3f2: lea rcx, [rip + 0x179d17]   ; 2b6110 "[EgAlt] Energy Generator tab installed: %d alt printings (x2 normal/foil), max-1 limit, fi"
13c3f9: mov dword ptr [rip + 0x5fa0fd], 1   ; 736500
13c403: mov qword ptr [rsp + 0x30], rax
13c408: mov eax, dword ptr [rip + 0x5fbe16]   ; 738224
13c40e: mov dword ptr [rsp + 0x28], eax
13c412: mov rax, qword ptr [rsp + 0x98]
13c41a: mov qword ptr [rsp + 0x20], rax
13c41f: call 0x2b5e91540   ; fn 1540
13c424: jmp 0x2b5fcc02e
13c429: movsxd r9, dword ptr [rsi + rdx + 1]
13c42e: lea r9, [rdx + r9 + 5]
13c433: mov edx, dword ptr [rax + 4]
13c436: cmp r9, rdx
13c439: sete dl
13c43c: movzx edx, dl
13c43f: and ecx, edx
13c441: jmp 0x2b5fcc30c
13c446: lea rdx, [rip - 0x8a70d]   ; b1d40
13c44d: mov rcx, rbx
13c450: lea r12, [rip + 0x178f3e]   ; 2b5395 "41 88 C3 E9"
13c457: call 0x2b5f17450   ; fn 87450
13c45c: mov eax, 0x34
13c461: jmp 0x2b5fcc4a1
13c463: mov rcx, r12
13c466: lea rdx, [rip + 0x1551f2]   ; 29165f "%2x"
13c46d: add r12, 2
13c471: lea r8, [rsp + 0x1a0]
13c479: call 0x2b60fc6e0   ; fn 26c6e0
13c47e: movsxd rax, dword ptr [rbx + 0x2000]
13c485: mov edx, dword ptr [rsp + 0x1a0]
13c48c: lea ecx, [rax + 1]
13c48f: mov dword ptr [rbx + 0x2000], ecx
13c495: mov byte ptr [rbx + rax], dl
13c498: movzx eax, byte ptr [r12]
13c49d: test al, al
13c49f: je 0x2b5fcc4ab
13c4a1: cmp al, 0x20
13c4a3: jne 0x2b5fcc463
13c4a5: add r12, 1
13c4a9: jmp 0x2b5fcc498
13c4ab: movsxd rdx, dword ptr [rbx + 0x2000]
13c4b2: mov rax, qword ptr [rbx + 0x2008]
13c4b9: lea r12, [rip + 0x178ee1]   ; 2b53a1 "48 8B CF 48 8B 94 EF"
13c4c0: lea rcx, [rax + rdx + 4]
13c4c5: mov rax, qword ptr [rsp + 0xa8]
13c4cd: sub rax, rcx
13c4d0: movsxd rcx, eax
13c4d3: cmp rcx, rax
13c4d6: sete cl
13c4d9: movzx ecx, cl
13c4dc: and dword ptr [rbx + 0x2004], ecx
13c4e2: mov dword ptr [rbx + rdx], eax
13c4e5: mov eax, dword ptr [rbx + 0x2000]
13c4eb: add eax, 4
13c4ee: mov dword ptr [rbx + 0x2000], eax
13c4f4: cdqe 
13c4f6: add rax, qword ptr [rbx + 0x2008]
13c4fd: mov qword ptr [rsp + 0x178], rax
13c505: mov eax, 0x34
13c50a: jmp 0x2b5fcc54a
13c50c: mov rcx, r12
13c50f: lea rdx, [rip + 0x155149]   ; 29165f "%2x"
13c516: add r12, 2
13c51a: lea r8, [rsp + 0x1a0]
13c522: call 0x2b60fc6e0   ; fn 26c6e0
13c527: movsxd rax, dword ptr [rbx + 0x2000]
13c52e: mov edx, dword ptr [rsp + 0x1a0]
13c535: lea ecx, [rax + 1]
13c538: mov dword ptr [rbx + 0x2000], ecx
13c53e: mov byte ptr [rbx + rax], dl
13c541: movzx eax, byte ptr [r12]
13c546: test al, al
13c548: je 0x2b5fcc554
13c54a: cmp al, 0x20
13c54c: jne 0x2b5fcc50c
13c54e: add r12, 1
13c552: jmp 0x2b5fcc541
13c554: movsxd rax, dword ptr [rbx + 0x2000]
13c55b: lea r12, [rip + 0x178e54]   ; 2b53b6 "42 8B 14 B2"
13c562: mov dword ptr [rbx + rax], 0x8fd0
13c569: mov eax, 0x34
13c56e: add dword ptr [rbx + 0x2000], 4
13c575: jmp 0x2b5fcc5b5
13c577: mov rcx, r12
13c57a: lea rdx, [rip + 0x1550de]   ; 29165f "%2x"
13c581: add r12, 2
13c585: lea r8, [rsp + 0x1a0]
13c58d: call 0x2b60fc6e0   ; fn 26c6e0
13c592: movsxd rax, dword ptr [rbx + 0x2000]
13c599: mov edx, dword ptr [rsp + 0x1a0]
13c5a0: lea ecx, [rax + 1]
13c5a3: mov dword ptr [rbx + 0x2000], ecx
13c5a9: mov byte ptr [rbx + rax], dl
13c5ac: movzx eax, byte ptr [r12]
13c5b1: test al, al
13c5b3: je 0x2b5fcc5bf
13c5b5: cmp al, 0x20
13c5b7: jne 0x2b5fcc577
13c5b9: add r12, 1
13c5bd: jmp 0x2b5fcc5ac
13c5bf: lea rdx, [rip + 0x14e5a]   ; 151420
13c5c6: mov rcx, rbx
13c5c9: lea r12, [rip + 0x178df2]   ; 2b53c2 "48 8B CB 8B D7 4C 8B 84 F3"
13c5d0: call 0x2b5f17450   ; fn 87450
13c5d5: lea rdx, [rip + 0x155083]   ; 29165f "%2x"
13c5dc: lea rcx, [rip + 0x169277]   ; 2a585a
13c5e3: lea r8, [rsp + 0x1a0]
13c5eb: call 0x2b60fc6e0   ; fn 26c6e0
13c5f0: movsxd rdx, dword ptr [rbx + 0x2000]
13c5f7: mov ecx, dword ptr [rsp + 0x1a0]
13c5fe: lea eax, [rdx + 1]
13c601: mov dword ptr [rbx + 0x2000], eax
13c607: cdqe 
13c609: mov byte ptr [rbx + rdx], cl
13c60c: mov rdx, qword ptr [rbx + 0x2008]
13c613: lea rdx, [rdx + rax + 4]
13c618: sub r13, rdx
13c61b: movsxd rdx, r13d
13c61e: cmp rdx, r13
13c621: sete dl
13c624: movzx edx, dl
13c627: and dword ptr [rbx + 0x2004], edx
13c62d: mov dword ptr [rbx + rax], r13d
13c631: mov eax, dword ptr [rbx + 0x2000]
13c637: add eax, 4
13c63a: mov dword ptr [rbx + 0x2000], eax
13c640: cdqe 
13c642: add rax, qword ptr [rbx + 0x2008]
13c649: mov qword ptr [rsp + 0x188], rax
13c651: mov eax, 0x34
13c656: jmp 0x2b5fcc696
13c658: mov rcx, r12
13c65b: lea rdx, [rip + 0x154ffd]   ; 29165f "%2x"
13c662: add r12, 2
13c666: lea r8, [rsp + 0x1a0]
13c66e: call 0x2b60fc6e0   ; fn 26c6e0
13c673: movsxd rax, dword ptr [rbx + 0x2000]
13c67a: mov edx, dword ptr [rsp + 0x1a0]
13c681: lea ecx, [rax + 1]
13c684: mov dword ptr [rbx + 0x2000], ecx
13c68a: mov byte ptr [rbx + rax], dl
13c68d: movzx eax, byte ptr [r12]
13c692: test al, al
13c694: je 0x2b5fcc6a0
13c696: cmp al, 0x20
13c698: jne 0x2b5fcc658
13c69a: add r12, 1
13c69e: jmp 0x2b5fcc68d
13c6a0: movsxd rax, dword ptr [rbx + 0x2000]
13c6a7: lea rdx, [rip + 0x13a92]   ; 150140
13c6ae: mov rcx, rbx
13c6b1: lea r12, [rip + 0x178d25]   ; 2b53dd "48 8B CF 8B D3"
13c6b8: mov dword ptr [rbx + rax], 0x8fd0
13c6bf: add dword ptr [rbx + 0x2000], 4
13c6c6: call 0x2b5f17450   ; fn 87450
13c6cb: lea rdx, [rip + 0x154f8d]   ; 29165f "%2x"
13c6d2: lea rcx, [rip + 0x169181]   ; 2a585a
13c6d9: lea r8, [rsp + 0x1a0]
13c6e1: call 0x2b60fc6e0   ; fn 26c6e0
13c6e6: movsxd rdx, dword ptr [rbx + 0x2000]
13c6ed: mov ecx, dword ptr [rsp + 0x1a0]
13c6f4: lea eax, [rdx + 1]
13c6f7: mov dword ptr [rbx + 0x2000], eax
13c6fd: cdqe 
13c6ff: mov byte ptr [rbx + rdx], cl
13c702: mov rdx, qword ptr [rbx + 0x2008]
13c709: mov rcx, qword ptr [rsp + 0x40]
13c70e: lea rdx, [rdx + rax + 4]
13c713: sub rcx, rdx
13c716: movsxd rdx, ecx
13c719: cmp rdx, rcx
13c71c: sete dl
13c71f: movzx edx, dl
13c722: and dword ptr [rbx + 0x2004], edx
13c728: mov dword ptr [rbx + rax], ecx
13c72b: mov eax, dword ptr [rbx + 0x2000]
13c731: add eax, 4
13c734: mov dword ptr [rbx + 0x2000], eax
13c73a: cdqe 
13c73c: add rax, qword ptr [rbx + 0x2008]
13c743: mov qword ptr [rsp + 0x198], rax
13c74b: mov eax, 0x34
13c750: jmp 0x2b5fcc790
13c752: mov rcx, r12
13c755: lea rdx, [rip + 0x154f03]   ; 29165f "%2x"
13c75c: add r12, 2
13c760: lea r8, [rsp + 0x1a0]
13c768: call 0x2b60fc6e0   ; fn 26c6e0
13c76d: movsxd rax, dword ptr [rbx + 0x2000]
13c774: mov edx, dword ptr [rsp + 0x1a0]
13c77b: lea ecx, [rax + 1]
13c77e: mov dword ptr [rbx + 0x2000], ecx
13c784: mov byte ptr [rbx + rax], dl
13c787: movzx eax, byte ptr [r12]
13c78c: test al, al
13c78e: je 0x2b5fcc79a
13c790: cmp al, 0x20
13c792: jne 0x2b5fcc752
13c794: add r12, 1
13c798: jmp 0x2b5fcc787
13c79a: lea rdx, [rip + 0x13a5f]   ; 150200
13c7a1: mov rcx, rbx
13c7a4: lea r12, [rip + 0x178c41]   ; 2b53ec "40 88 C6 E9"
13c7ab: call 0x2b5f17450   ; fn 87450
13c7b0: mov eax, 0x34
13c7b5: jmp 0x2b5fcc7f5
13c7b7: mov rcx, r12
13c7ba: lea rdx, [rip + 0x154e9e]   ; 29165f "%2x"
13c7c1: add r12, 2
13c7c5: lea r8, [rsp + 0x1a0]
13c7cd: call 0x2b60fc6e0   ; fn 26c6e0
13c7d2: movsxd rax, dword ptr [rbx + 0x2000]
13c7d9: mov edx, dword ptr [rsp + 0x1a0]
13c7e0: lea ecx, [rax + 1]
13c7e3: mov dword ptr [rbx + 0x2000], ecx
13c7e9: mov byte ptr [rbx + rax], dl
13c7ec: movzx eax, byte ptr [r12]
13c7f1: test al, al
13c7f3: je 0x2b5fcc7ff
13c7f5: cmp al, 0x20
13c7f7: jne 0x2b5fcc7b7
13c7f9: add r12, 1
13c7fd: jmp 0x2b5fcc7ec
13c7ff: movsxd rdx, dword ptr [rbx + 0x2000]
13c806: mov rax, qword ptr [rbx + 0x2008]
13c80d: lea rcx, [rax + rdx + 4]
13c812: mov rax, qword ptr [rsp + 0xb0]
13c81a: sub rax, rcx
13c81d: movsxd rcx, eax
13c820: cmp rcx, rax
13c823: sete cl
13c826: movzx ecx, cl
13c829: and dword ptr [rbx + 0x2004], ecx
13c82f: mov dword ptr [rbx + rdx], eax
13c832: mov eax, dword ptr [rbx + 0x2000]
13c838: add eax, 4
13c83b: mov dword ptr [rbx + 0x2000], eax
13c841: jmp 0x2b5fcb9e7
13c846: cmp dword ptr [rsi + 0x19ad81], 0xffea8b3b
13c850: jne 0x2b5fcc2ee
13c856: cmp byte ptr [rsi + 0x456b2], 0xe8
13c85d: jne 0x2b5fcc2ee
13c863: cmp dword ptr [rsi + 0x456b3], 0x2318b9
13c86d: jne 0x2b5fcc2ee
13c873: lea rcx, [rip + 0x1797ef]   ; 2b6069 "cd.open"
13c87a: lea r8, [rip + 0x1797d3]   ; 2b6054 "48 8B CF 48 8B F0 E8"
13c881: mov edx, 0x19ad6a
13c886: call 0x2b5eb9750   ; fn 29750
13c88b: mov ecx, eax
13c88d: test eax, eax
13c88f: je 0x2b5fcc2f0
13c895: lea rcx, [rip + 0x1797de]   ; 2b607a "cd.draw"
13c89c: lea r8, [rip + 0x1797ce]   ; 2b6071 "44 8B C0"
13c8a3: mov edx, 0x456be
13c8a8: call 0x2b5eb9750   ; fn 29750
13c8ad: mov ecx, eax
13c8af: jmp 0x2b5fcc2f0
13c8b4: nop dword ptr [rax]
13c8b8: cmp dword ptr [rsi + 0x19b3ee], 0x85a8
13c8c2: jne 0x2b5fcc2ce
13c8c8: cmp dword ptr [rsi + 0x195b73], 0xd4a98d48
13c8d2: jne 0x2b5fcc2ce
13c8d8: cmp dword ptr [rsi + 0x195b76], 0x2d4
13c8e2: jne 0x2b5fcc2ce
13c8e8: movabs rax, 0x5e98b98348
13c8f2: cmp qword ptr [rsi + 0x195b5a], rax
13c8f9: jne 0x2b5fcc2ce
13c8ff: and r8d, 1
13c903: je 0x2b5fcc2ce
13c909: mov rcx, rsi
13c90c: call 0x2b5ea4ef0   ; fn 14ef0
13c911: mov qword ptr [rsp + 0x48], rax
13c916: mov rdi, rax
13c919: test rax, rax
13c91c: je 0x2b5fcdc37
13c922: mov edx, 0x2010
13c927: mov ecx, 1
13c92c: xor ebp, ebp
13c92e: call 0x2b60fca80   ; fn 26ca80
13c933: mov qword ptr [rsp + 0x58], rbx
13c938: mov dword ptr [rax + 0x2004], 1
13c942: mov r15, rax
13c945: mov rax, rdi
13c948: mov qword ptr [r15 + 0x2008], rdi
13c94f: lea rdi, [rip + 0x18c0b2]   ; 2c8a08
13c956: movsxd rdx, dword ptr [r15 + 0x2000]
13c95d: lea rbx, [rip + 0x178f2c]   ; 2b5890 "51 52 41 50 41 51 41 52 41 53 48 83 EC 28"
13c964: add rax, rdx
13c967: mov qword ptr [r13 + rbp*8], rax
13c96c: mov eax, 0x35
13c971: jmp 0x2b5fcc9b5
13c973: mov rcx, rbx
13c976: lea rdx, [rip + 0x154ce2]   ; 29165f "%2x"
13c97d: add rbx, 2
13c981: lea r8, [rsp + 0x108]
13c989: call 0x2b60fc6e0   ; fn 26c6e0
13c98e: movsxd rax, dword ptr [r15 + 0x2000]
13c995: mov edx, dword ptr [rsp + 0x108]
13c99c: lea ecx, [rax + 1]
13c99f: mov dword ptr [r15 + 0x2000], ecx
13c9a6: mov byte ptr [r15 + rax], dl
13c9aa: movzx eax, byte ptr [rbx]
13c9ad: test al, al
13c9af: je 0x2b5fcda72
13c9b5: cmp al, 0x20
13c9b7: jne 0x2b5fcc973
13c9b9: add rbx, 1
13c9bd: jmp 0x2b5fcc9aa
13c9bf: mov rcx, rsi
13c9c2: call 0x2b5ea4ef0   ; fn 14ef0
13c9c7: mov qword ptr [rsp + 0x48], rax
13c9cc: mov rdi, rax
13c9cf: test rax, rax
13c9d2: je 0x2b5fcd3af
13c9d8: mov edx, 0x2010
13c9dd: mov ecx, 1
13c9e2: xor r15d, r15d
13c9e5: call 0x2b60fca80   ; fn 26ca80
13c9ea: mov dword ptr [rax + 0x2004], 1
13c9f4: mov rbp, rax
13c9f7: mov qword ptr [rax + 0x2008], rdi
13c9fe: mov rax, rdi
13ca01: movsxd rdx, dword ptr [rbp + 0x2000]
13ca08: lea rdi, [rip + 0x178e49]   ; 2b5858 "51 52 41 50 41 51 41 52 41 53 48 83 EC 28 BA"
13ca0f: lea r12, [rax + rdx]
13ca13: mov eax, 0x35
13ca18: jmp 0x2b5fcca52
13ca1a: mov rcx, rdi
13ca1d: lea rdx, [rip + 0x154c3b]   ; 29165f "%2x"
13ca24: mov r8, r13
13ca27: add rdi, 2
13ca2b: call 0x2b60fc6e0   ; fn 26c6e0
13ca30: movsxd rax, dword ptr [rbp + 0x2000]
13ca37: mov edx, dword ptr [rsp + 0x130]
13ca3e: lea ecx, [rax + 1]
13ca41: mov dword ptr [rbp + 0x2000], ecx
13ca47: mov byte ptr [rbp + rax], dl
13ca4b: movzx eax, byte ptr [rdi]
13ca4e: test al, al
13ca50: je 0x2b5fcca5c
13ca52: cmp al, 0x20
13ca54: jne 0x2b5fcca1a
13ca56: add rdi, 1
13ca5a: jmp 0x2b5fcca4b
13ca5c: movsxd rax, dword ptr [rbp + 0x2000]
13ca63: lea rdi, [rip + 0x15719e]   ; 293c08 "48 B8"
13ca6a: mov dword ptr [rbp + rax], r15d
13ca6f: mov eax, 0x34
13ca74: add dword ptr [rbp + 0x2000], 4
13ca7b: jmp 0x2b5fccab5
13ca7d: mov rcx, rdi
13ca80: lea rdx, [rip + 0x154bd8]   ; 29165f "%2x"
13ca87: mov r8, r13
13ca8a: add rdi, 2
13ca8e: call 0x2b60fc6e0   ; fn 26c6e0
13ca93: movsxd rax, dword ptr [rbp + 0x2000]
13ca9a: mov edx, dword ptr [rsp + 0x130]
13caa1: lea ecx, [rax + 1]
13caa4: mov dword ptr [rbp + 0x2000], ecx
13caaa: mov byte ptr [rbp + rax], dl
13caae: movzx eax, byte ptr [rdi]
13cab1: test al, al
13cab3: je 0x2b5fccabf
13cab5: cmp al, 0x20
13cab7: jne 0x2b5fcca7d
13cab9: add rdi, 1
13cabd: jmp 0x2b5fccaae
13cabf: movsxd rax, dword ptr [rbp + 0x2000]
13cac6: lea rdi, [rip - 0x12dd8d]   ; ed40
13cacd: mov qword ptr [rbp + rax], rdi
13cad2: lea rdi, [rip + 0x178cef]   ; 2b57c8 "FF D0 48 83 C4 28 41 5B 41 5A 41 59 41 58 5A 59 C3"
13cad9: mov eax, 0x46
13cade: add dword ptr [rbp + 0x2000], 8
13cae5: jmp 0x2b5fccb1f
13cae7: mov rcx, rdi
13caea: lea rdx, [rip + 0x154b6e]   ; 29165f "%2x"
13caf1: mov r8, r13
13caf4: add rdi, 2
13caf8: call 0x2b60fc6e0   ; fn 26c6e0
13cafd: movsxd rax, dword ptr [rbp + 0x2000]
13cb04: mov edx, dword ptr [rsp + 0x130]
13cb0b: lea ecx, [rax + 1]
13cb0e: mov dword ptr [rbp + 0x2000], ecx
13cb14: mov byte ptr [rbp + rax], dl
13cb18: movzx eax, byte ptr [rdi]
13cb1b: test al, al
13cb1d: je 0x2b5fccb29
13cb1f: cmp al, 0x20
13cb21: jne 0x2b5fccae7
13cb23: add rdi, 1
13cb27: jmp 0x2b5fccb18
13cb29: lea rax, [rip + 0x18bf30]   ; 2c8a60
13cb30: mov rcx, qword ptr [rsp + 0x48]
13cb35: mov rdx, rbp
13cb38: mov dword ptr [rsp + 0x130], 0xe8
13cb43: mov edi, dword ptr [rax + r15*4]
13cb47: add r15, 1
13cb4b: lea rax, [rsi + rdi + 5]
13cb50: sub r12, rax
13cb53: mov dword ptr [rsp + 0x131], r12d
13cb5b: movsxd r12, dword ptr [rbp + 0x2000]
13cb62: mov r8, r12
13cb65: call 0x2b60fca40   ; fn 26ca40
13cb6a: call qword ptr [rsp + 0x50]
13cb6e: mov rdx, qword ptr [rsp + 0x48]
13cb73: mov r8, r12
13cb76: mov rcx, rax
13cb79: call qword ptr [rsp + 0x40]
13cb7d: lea rcx, [rsi + rdi]
13cb81: mov r8d, 5
13cb87: mov rdx, r13
13cb8a: call 0x2b5ea4f70   ; fn 14f70
13cb8f: cmp r15, 3
13cb93: je 0x2b5fcd396
13cb99: mov rax, qword ptr [rbp + 0x2008]
13cba0: jmp 0x2b5fcca01
13cba5: mov rcx, rsi
13cba8: call 0x2b5ea4ef0   ; fn 14ef0
13cbad: mov r12, rax
13cbb0: test rax, rax
13cbb3: je 0x2b5fccc3b
13cbb9: mov edx, 0x2010
13cbbe: mov ecx, 1
13cbc3: lea rdi, [rip + 0x178d2e]   ; 2b58f8 "51 52 41 50 41 51 41 52 41 53 48 83 EC 28 4C 8B C7 48 B8"
13cbca: call 0x2b60fca80   ; fn 26ca80
13cbcf: mov dword ptr [rax + 0x2004], 1
13cbd9: mov r15, rax
13cbdc: mov qword ptr [rax + 0x2008], r12
13cbe3: mov eax, dword ptr [rax + 0x2000]
13cbe9: mov dword ptr [rsp + 0x48], eax
13cbed: mov eax, 0x35
13cbf2: jmp 0x2b5fccc31
13cbf4: mov rcx, rdi
13cbf7: lea rdx, [rip + 0x154a61]   ; 29165f "%2x"
13cbfe: mov r8, r13
13cc01: add rdi, 2
13cc05: call 0x2b60fc6e0   ; fn 26c6e0
13cc0a: movsxd rax, dword ptr [r15 + 0x2000]
13cc11: mov edx, dword ptr [rsp + 0x130]
13cc18: lea ecx, [rax + 1]
13cc1b: mov dword ptr [r15 + 0x2000], ecx
13cc22: mov byte ptr [r15 + rax], dl
13cc26: movzx eax, byte ptr [rdi]
13cc29: test al, al
13cc2b: je 0x2b5fcd3bb
13cc31: cmp al, 0x20
13cc33: jne 0x2b5fccbf4
13cc35: add rdi, 1
13cc39: jmp 0x2b5fccc26
13cc3b: lea rdx, [rip + 0x178c43]   ; 2b5885 "no page"
13cc42: jmp 0x2b5fcc324
13cc47: movsxd rdx, dword ptr [rdi + 0x2000]
13cc4e: lea rax, [rsi + 0x1c94d0]
13cc55: mov rcx, qword ptr [rdi + 0x2008]
13cc5c: lea rbp, [rip + 0x178a5d]   ; 2b56c0 "0F BF 40 0E 41 83 BD 80 43 00 00 01 75"
13cc63: lea rcx, [rcx + rdx + 4]
13cc68: sub rax, rcx
13cc6b: movsxd rcx, eax
13cc6e: cmp rcx, rax
13cc71: sete cl
13cc74: movzx ecx, cl
13cc77: and dword ptr [rdi + 0x2004], ecx
13cc7d: mov dword ptr [rdi + rdx], eax
13cc80: mov eax, dword ptr [rdi + 0x2000]
13cc86: lea r12d, [rax + 4]
13cc8a: mov rax, qword ptr [rdi + 0x2008]
13cc91: mov dword ptr [rdi + 0x2000], r12d
13cc98: mov qword ptr [rsp + 0x60], rax
13cc9d: mov eax, 0x30
13cca2: jmp 0x2b5fcccdc
13cca4: mov rcx, rbp
13cca7: lea rdx, [rip + 0x1549b1]   ; 29165f "%2x"
13ccae: mov r8, r13
13ccb1: add rbp, 2
13ccb5: call 0x2b60fc6e0   ; fn 26c6e0
13ccba: movsxd rax, dword ptr [rdi + 0x2000]
13ccc1: mov edx, dword ptr [rsp + 0x130]
13ccc8: lea ecx, [rax + 1]
13cccb: mov dword ptr [rdi + 0x2000], ecx
13ccd1: mov byte ptr [rdi + rax], dl
13ccd4: movzx eax, byte ptr [rbp]
13ccd8: test al, al
13ccda: je 0x2b5fccce6
13ccdc: cmp al, 0x20
13ccde: jne 0x2b5fccca4
13cce0: add rbp, 1
13cce4: jmp 0x2b5fcccd4
13cce6: movsxd rax, dword ptr [rdi + 0x2000]
13cced: lea rdx, [rip + 0x15496b]   ; 29165f "%2x"
13ccf4: mov r8, r13
13ccf7: lea rcx, [rip + 0x174210]   ; 2b0f0e
13ccfe: lea r15, [rip + 0x1789e2]   ; 2b56e7 "C1 E0 03 52 51 99 B9"
13cd05: lea rbp, [rdi + rax]
13cd09: call 0x2b60fc6e0   ; fn 26c6e0
13cd0e: movsxd rax, dword ptr [rdi + 0x2000]
13cd15: mov edx, dword ptr [rsp + 0x130]
13cd1c: lea ecx, [rax + 1]
13cd1f: mov dword ptr [rdi + 0x2000], ecx
13cd25: mov byte ptr [rdi + rax], dl
13cd28: mov eax, 0x43
13cd2d: jmp 0x2b5fccd67
13cd2f: mov rcx, r15
13cd32: lea rdx, [rip + 0x154926]   ; 29165f "%2x"
13cd39: mov r8, r13
13cd3c: add r15, 2
13cd40: call 0x2b60fc6e0   ; fn 26c6e0
13cd45: movsxd rax, dword ptr [rdi + 0x2000]
13cd4c: mov edx, dword ptr [rsp + 0x130]
13cd53: lea ecx, [rax + 1]
13cd56: mov dword ptr [rdi + 0x2000], ecx
13cd5c: mov byte ptr [rdi + rax], dl
13cd5f: movzx eax, byte ptr [r15]
13cd63: test al, al
13cd65: je 0x2b5fccd71
13cd67: cmp al, 0x20
13cd69: jne 0x2b5fccd2f
13cd6b: add r15, 1
13cd6f: jmp 0x2b5fccd5f
13cd71: movsxd rax, dword ptr [rdi + 0x2000]
13cd78: lea r15, [rip + 0x17897d]   ; 2b56fc "F7 F9 59 5A"
13cd7f: mov dword ptr [rdi + rax], r14d
13cd83: mov eax, 0x46
13cd88: add dword ptr [rdi + 0x2000], 4
13cd8f: jmp 0x2b5fccdc9
13cd91: mov rcx, r15
13cd94: lea rdx, [rip + 0x1548c4]   ; 29165f "%2x"
13cd9b: mov r8, r13
13cd9e: add r15, 2
13cda2: call 0x2b60fc6e0   ; fn 26c6e0
13cda7: movsxd rax, dword ptr [rdi + 0x2000]
13cdae: mov edx, dword ptr [rsp + 0x130]
13cdb5: lea ecx, [rax + 1]
13cdb8: mov dword ptr [rdi + 0x2000], ecx
13cdbe: mov byte ptr [rdi + rax], dl
13cdc1: movzx eax, byte ptr [r15]
13cdc5: test al, al
13cdc7: je 0x2b5fccdd3
13cdc9: cmp al, 0x20
13cdcb: jne 0x2b5fccd91
13cdcd: add r15, 1
13cdd1: jmp 0x2b5fccdc1
13cdd3: movsxd rax, dword ptr [rdi + 0x2000]
13cdda: lea rdx, [rbp + 1]
13cdde: add rax, rdi
13cde1: sub rax, rdx
13cde4: mov byte ptr [rbp], al
13cde7: lea rbp, [rip + 0x17891a]   ; 2b5708 "41 0F AF C7 E9"
13cdee: mov eax, 0x34
13cdf3: jmp 0x2b5fcce2d
13cdf5: mov rcx, rbp
13cdf8: lea rdx, [rip + 0x154860]   ; 29165f "%2x"
13cdff: mov r8, r13
13ce02: add rbp, 2
13ce06: call 0x2b60fc6e0   ; fn 26c6e0
13ce0b: movsxd rax, dword ptr [rdi + 0x2000]
13ce12: mov edx, dword ptr [rsp + 0x130]
13ce19: lea ecx, [rax + 1]
13ce1c: mov dword ptr [rdi + 0x2000], ecx
13ce22: mov byte ptr [rdi + rax], dl
13ce25: movzx eax, byte ptr [rbp]
13ce29: test al, al
13ce2b: je 0x2b5fcce37
13ce2d: cmp al, 0x20
13ce2f: jne 0x2b5fccdf5
13ce31: add rbp, 1
13ce35: jmp 0x2b5fcce25
13ce37: movsxd rdx, dword ptr [rdi + 0x2000]
13ce3e: mov rcx, qword ptr [rdi + 0x2008]
13ce45: lea rax, [rsi + 0x1cd889]
13ce4c: lea rbp, [rip + 0x1788c4]   ; 2b5717 "41 83 BC 24 80 43 00 00 01 75"
13ce53: lea rcx, [rcx + rdx + 4]
13ce58: sub rax, rcx
13ce5b: movsxd rcx, eax
13ce5e: cmp rcx, rax
13ce61: sete cl
13ce64: movzx ecx, cl
13ce67: and dword ptr [rdi + 0x2004], ecx
13ce6d: mov dword ptr [rdi + rdx], eax
13ce70: mov eax, dword ptr [rdi + 0x2000]
13ce76: add eax, 4
13ce79: mov dword ptr [rsp + 0xb0], eax
13ce80: mov dword ptr [rdi + 0x2000], eax
13ce86: mov rax, qword ptr [rdi + 0x2008]
13ce8d: mov qword ptr [rsp + 0x68], rax
13ce92: mov eax, 0x34
13ce97: jmp 0x2b5fcced1
13ce99: mov rcx, rbp
13ce9c: lea rdx, [rip + 0x1547bc]   ; 29165f "%2x"
13cea3: mov r8, r13
13cea6: add rbp, 2
13ceaa: call 0x2b60fc6e0   ; fn 26c6e0
13ceaf: movsxd rax, dword ptr [rdi + 0x2000]
13ceb6: mov edx, dword ptr [rsp + 0x130]
13cebd: lea ecx, [rax + 1]
13cec0: mov dword ptr [rdi + 0x2000], ecx
13cec6: mov byte ptr [rdi + rax], dl
13cec9: movzx eax, byte ptr [rbp]
13cecd: test al, al
13cecf: je 0x2b5fccedb
13ced1: cmp al, 0x20
13ced3: jne 0x2b5fcce99
13ced5: add rbp, 1
13ced9: jmp 0x2b5fccec9
13cedb: movsxd rax, dword ptr [rdi + 0x2000]
13cee2: lea rdx, [rip + 0x154776]   ; 29165f "%2x"
13cee9: mov r8, r13
13ceec: lea rcx, [rip + 0x17401b]   ; 2b0f0e
13cef3: lea r15, [rip + 0x17883b]   ; 2b5735 "50 8B C1"
13cefa: lea rbp, [rdi + rax]
13cefe: call 0x2b60fc6e0   ; fn 26c6e0
13cf03: movsxd rax, dword ptr [rdi + 0x2000]
13cf0a: mov edx, dword ptr [rsp + 0x130]
13cf11: lea ecx, [rax + 1]
13cf14: mov dword ptr [rdi + 0x2000], ecx
13cf1a: mov byte ptr [rdi + rax], dl
13cf1d: mov eax, 0x35
13cf22: jmp 0x2b5fccf5c
13cf24: mov rcx, r15
13cf27: lea rdx, [rip + 0x154731]   ; 29165f "%2x"
13cf2e: mov r8, r13
13cf31: add r15, 2
13cf35: call 0x2b60fc6e0   ; fn 26c6e0
13cf3a: movsxd rax, dword ptr [rdi + 0x2000]
13cf41: mov edx, dword ptr [rsp + 0x130]
13cf48: lea ecx, [rax + 1]
13cf4b: mov dword ptr [rdi + 0x2000], ecx
13cf51: mov byte ptr [rdi + rax], dl
13cf54: movzx eax, byte ptr [r15]
13cf58: test al, al
13cf5a: je 0x2b5fccf66
13cf5c: cmp al, 0x20
13cf5e: jne 0x2b5fccf24
13cf60: add r15, 1
13cf64: jmp 0x2b5fccf54
13cf66: lea r15, [rip + 0x17877a]   ; 2b56e7 "C1 E0 03 52 51 99 B9"
13cf6d: mov eax, 0x43
13cf72: jmp 0x2b5fccfac
13cf74: mov rcx, r15
13cf77: lea rdx, [rip + 0x1546e1]   ; 29165f "%2x"
13cf7e: mov r8, r13
13cf81: add r15, 2
13cf85: call 0x2b60fc6e0   ; fn 26c6e0
13cf8a: movsxd rax, dword ptr [rdi + 0x2000]
13cf91: mov edx, dword ptr [rsp + 0x130]
13cf98: lea ecx, [rax + 1]
13cf9b: mov dword ptr [rdi + 0x2000], ecx
13cfa1: mov byte ptr [rdi + rax], dl
13cfa4: movzx eax, byte ptr [r15]
13cfa8: test al, al
13cfaa: je 0x2b5fccfb6
13cfac: cmp al, 0x20
13cfae: jne 0x2b5fccf74
13cfb0: add r15, 1
13cfb4: jmp 0x2b5fccfa4
13cfb6: movsxd rax, dword ptr [rdi + 0x2000]
13cfbd: lea r15, [rip + 0x178738]   ; 2b56fc "F7 F9 59 5A"
13cfc4: mov dword ptr [rdi + rax], r14d
13cfc8: mov eax, 0x46
13cfcd: add dword ptr [rdi + 0x2000], 4
13cfd4: jmp 0x2b5fcd00e
13cfd6: mov rcx, r15
13cfd9: lea rdx, [rip + 0x15467f]   ; 29165f "%2x"
13cfe0: mov r8, r13
13cfe3: add r15, 2
13cfe7: call 0x2b60fc6e0   ; fn 26c6e0
13cfec: movsxd rax, dword ptr [rdi + 0x2000]
13cff3: mov edx, dword ptr [rsp + 0x130]
13cffa: lea ecx, [rax + 1]
13cffd: mov dword ptr [rdi + 0x2000], ecx
13d003: mov byte ptr [rdi + rax], dl
13d006: movzx eax, byte ptr [r15]
13d00a: test al, al
13d00c: je 0x2b5fcd018
13d00e: cmp al, 0x20
13d010: jne 0x2b5fccfd6
13d012: add r15, 1
13d016: jmp 0x2b5fcd006
13d018: lea r15, [rip + 0x178721]   ; 2b5740 "8B C8 58 39 4C 24 68 7E 04 89 4C 24 68"
13d01f: mov eax, 0x38
13d024: jmp 0x2b5fcd05e
13d026: mov rcx, r15
13d029: lea rdx, [rip + 0x15462f]   ; 29165f "%2x"
13d030: mov r8, r13
13d033: add r15, 2
13d037: call 0x2b60fc6e0   ; fn 26c6e0
13d03c: movsxd rax, dword ptr [rdi + 0x2000]
13d043: mov edx, dword ptr [rsp + 0x130]
13d04a: lea ecx, [rax + 1]
13d04d: mov dword ptr [rdi + 0x2000], ecx
13d053: mov byte ptr [rdi + rax], dl
13d056: movzx eax, byte ptr [r15]
13d05a: test al, al
13d05c: je 0x2b5fcd068
13d05e: cmp al, 0x20
13d060: jne 0x2b5fcd026
13d062: add r15, 1
13d066: jmp 0x2b5fcd056
13d068: movsxd rax, dword ptr [rdi + 0x2000]
13d06f: lea rdx, [rbp + 1]
13d073: add rax, rdi
13d076: sub rax, rdx
13d079: mov byte ptr [rbp], al
13d07c: lea rbp, [rip + 0x1786e4]   ; 2b5767 "89 4C 24 70 48 8D 54 24 20 E9"
13d083: mov eax, 0x38
13d088: jmp 0x2b5fcd0c2
13d08a: mov rcx, rbp
13d08d: lea rdx, [rip + 0x1545cb]   ; 29165f "%2x"
13d094: mov r8, r13
13d097: add rbp, 2
13d09b: call 0x2b60fc6e0   ; fn 26c6e0
13d0a0: movsxd rax, dword ptr [rdi + 0x2000]
13d0a7: mov edx, dword ptr [rsp + 0x130]
13d0ae: lea ecx, [rax + 1]
13d0b1: mov dword ptr [rdi + 0x2000], ecx
13d0b7: mov byte ptr [rdi + rax], dl
13d0ba: movzx eax, byte ptr [rbp]
13d0be: test al, al
13d0c0: je 0x2b5fcd0cc
13d0c2: cmp al, 0x20
13d0c4: jne 0x2b5fcd08a
13d0c6: add rbp, 1
13d0ca: jmp 0x2b5fcd0ba
13d0cc: movsxd rdx, dword ptr [rdi + 0x2000]
13d0d3: mov rcx, qword ptr [rdi + 0x2008]
13d0da: lea rax, [rsi + 0x1c952f]
13d0e1: lea rbp, [rip + 0x1786a0]   ; 2b5788 "51 52 41 50 41 51 41 52 41 53 48 83 EC 28 4C 89 E1 48 B8"
13d0e8: lea rcx, [rcx + rdx + 4]
13d0ed: sub rax, rcx
13d0f0: movsxd rcx, eax
13d0f3: cmp rcx, rax
13d0f6: sete cl
13d0f9: movzx ecx, cl
13d0fc: and dword ptr [rdi + 0x2004], ecx
13d102: mov dword ptr [rdi + rdx], eax
13d105: mov eax, dword ptr [rdi + 0x2000]
13d10b: add eax, 4
13d10e: mov dword ptr [rsp + 0xa8], eax
13d115: mov dword ptr [rdi + 0x2000], eax
13d11b: mov rax, qword ptr [rdi + 0x2008]
13d122: mov qword ptr [rsp + 0x70], rax
13d127: mov eax, 0x35
13d12c: jmp 0x2b5fcd166
13d12e: mov rcx, rbp
13d131: lea rdx, [rip + 0x154527]   ; 29165f "%2x"
13d138: mov r8, r13
13d13b: add rbp, 2
13d13f: call 0x2b60fc6e0   ; fn 26c6e0
13d144: movsxd rax, dword ptr [rdi + 0x2000]
13d14b: mov edx, dword ptr [rsp + 0x130]
13d152: lea ecx, [rax + 1]
13d155: mov dword ptr [rdi + 0x2000], ecx
13d15b: mov byte ptr [rdi + rax], dl
13d15e: movzx eax, byte ptr [rbp]
13d162: test al, al
13d164: je 0x2b5fcd170
13d166: cmp al, 0x20
13d168: jne 0x2b5fcd12e
13d16a: add rbp, 1
13d16e: jmp 0x2b5fcd15e
13d170: movsxd rax, dword ptr [rdi + 0x2000]
13d177: lea rcx, [rip - 0x13710e]   ; 6070
13d17e: lea rbp, [rip + 0x178643]   ; 2b57c8 "FF D0 48 83 C4 28 41 5B 41 5A 41 59 41 58 5A 59 C3"
13d185: mov qword ptr [rdi + rax], rcx
13d189: mov eax, 0x46
13d18e: add dword ptr [rdi + 0x2000], 8
13d195: jmp 0x2b5fcd1cf
13d197: mov rcx, rbp
13d19a: lea rdx, [rip + 0x1544be]   ; 29165f "%2x"
13d1a1: mov r8, r13
13d1a4: add rbp, 2
13d1a8: call 0x2b60fc6e0   ; fn 26c6e0
13d1ad: movsxd rax, dword ptr [rdi + 0x2000]
13d1b4: mov edx, dword ptr [rsp + 0x130]
13d1bb: lea ecx, [rax + 1]
13d1be: mov dword ptr [rdi + 0x2000], ecx
13d1c4: mov byte ptr [rdi + rax], dl
13d1c7: movzx eax, byte ptr [rbp]
13d1cb: test al, al
13d1cd: je 0x2b5fcd1d9
13d1cf: cmp al, 0x20
13d1d1: jne 0x2b5fcd197
13d1d3: add rbp, 1
13d1d7: jmp 0x2b5fcd1c7
13d1d9: mov rax, qword ptr [rdi + 0x2008]
13d1e0: lea rbp, [rip + 0x178614]   ; 2b57fb "48 8B CE 48 B8"
13d1e7: mov qword ptr [rsp + 0x80], rax
13d1ef: mov eax, dword ptr [rdi + 0x2000]
13d1f5: mov dword ptr [rsp + 0x90], eax
13d1fc: mov eax, 0x34
13d201: jmp 0x2b5fcd23b
13d203: mov rcx, rbp
13d206: lea rdx, [rip + 0x154452]   ; 29165f "%2x"
13d20d: mov r8, r13
13d210: add rbp, 2
13d214: call 0x2b60fc6e0   ; fn 26c6e0
13d219: movsxd rax, dword ptr [rdi + 0x2000]
13d220: mov edx, dword ptr [rsp + 0x130]
13d227: lea ecx, [rax + 1]
13d22a: mov dword ptr [rdi + 0x2000], ecx
13d230: mov byte ptr [rdi + rax], dl
13d233: movzx eax, byte ptr [rbp]
13d237: test al, al
13d239: je 0x2b5fcd245
13d23b: cmp al, 0x20
13d23d: jne 0x2b5fcd203
13d23f: add rbp, 1
13d243: jmp 0x2b5fcd233
13d245: movsxd rax, dword ptr [rdi + 0x2000]
13d24c: lea rdx, [rsi + 0x28d370]
13d253: lea rbp, [rip + 0x1785b0]   ; 2b580a "48 83 EC 20 FF D0 48 83 C4 20"
13d25a: mov qword ptr [rdi + rax], rdx
13d25e: mov eax, 0x34
13d263: add dword ptr [rdi + 0x2000], 8
13d26a: jmp 0x2b5fcd2a4
13d26c: mov rcx, rbp
13d26f: lea rdx, [rip + 0x1543e9]   ; 29165f "%2x"
13d276: mov r8, r13
13d279: add rbp, 2
13d27d: call 0x2b60fc6e0   ; fn 26c6e0
13d282: movsxd rax, dword ptr [rdi + 0x2000]
13d289: mov edx, dword ptr [rsp + 0x130]
13d290: lea ecx, [rax + 1]
13d293: mov dword ptr [rdi + 0x2000], ecx
13d299: mov byte ptr [rdi + rax], dl
13d29c: movzx eax, byte ptr [rbp]
13d2a0: test al, al
13d2a2: je 0x2b5fcd2ae
13d2a4: cmp al, 0x20
13d2a6: jne 0x2b5fcd26c
13d2a8: add rbp, 1
13d2ac: jmp 0x2b5fcd29c
13d2ae: lea rbp, [rip + 0x178573]   ; 2b5828 "48 8D 4D A7 48 8B D6 4D 8D 87 D0 BE FF FF"
13d2b5: mov eax, 0x34
13d2ba: jmp 0x2b5fcd2f4
13d2bc: mov rcx, rbp
13d2bf: lea rdx, [rip + 0x154399]   ; 29165f "%2x"
13d2c6: mov r8, r13
13d2c9: add rbp, 2
13d2cd: call 0x2b60fc6e0   ; fn 26c6e0
13d2d2: movsxd rax, dword ptr [rdi + 0x2000]
13d2d9: mov edx, dword ptr [rsp + 0x130]
13d2e0: lea ecx, [rax + 1]
13d2e3: mov dword ptr [rdi + 0x2000], ecx
13d2e9: mov byte ptr [rdi + rax], dl
13d2ec: movzx eax, byte ptr [rbp]
13d2f0: test al, al
13d2f2: je 0x2b5fcd2fe
13d2f4: cmp al, 0x20
13d2f6: jne 0x2b5fcd2bc
13d2f8: add rbp, 1
13d2fc: jmp 0x2b5fcd2ec
13d2fe: lea rdx, [rip - 0xe53b5]   ; 57f50
13d305: mov rcx, rdi
13d308: call 0x2b5f17450   ; fn 87450
13d30d: lea rdx, [rip + 0x15434b]   ; 29165f "%2x"
13d314: lea rcx, [rip + 0x16853f]   ; 2a585a
13d31b: mov r8, r13
13d31e: call 0x2b60fc6e0   ; fn 26c6e0
13d323: movsxd rdx, dword ptr [rdi + 0x2000]
13d32a: mov ecx, dword ptr [rsp + 0x130]
13d331: lea eax, [rdx + 1]
13d334: mov dword ptr [rdi + 0x2000], eax
13d33a: cdqe 
13d33c: mov byte ptr [rdi + rdx], cl
13d33f: mov rcx, qword ptr [rdi + 0x2008]
13d346: lea rdx, [rsi + 0x1cd21a]
13d34d: lea rcx, [rcx + rax + 4]
13d352: sub rdx, rcx
13d355: movsxd rcx, edx
13d358: cmp rcx, rdx
13d35b: sete cl
13d35e: movzx ecx, cl
13d361: and dword ptr [rdi + 0x2004], ecx
13d367: mov dword ptr [rdi + rax], edx
13d36a: mov eax, dword ptr [rdi + 0x2000]
13d370: mov r9d, dword ptr [rdi + 0x2004]
13d377: add eax, 4
13d37a: mov dword ptr [rdi + 0x2000], eax
13d380: test r9d, r9d
13d383: jne 0x2b5fcd861
13d389: mov rcx, rdi
13d38c: call 0x2b60fca88   ; fn 26ca88
13d391: jmp 0x2b5fcc1fc
13d396: mov rcx, rbp
13d399: call 0x2b60fca88   ; fn 26ca88
13d39e: lea rcx, [rip + 0x178bab]   ; 2b5f50 "[EgAlt] crest face-art hooks: 3 view sites"
13d3a5: call 0x2b5e91540   ; fn 1540
13d3aa: jmp 0x2b5fcc246
13d3af: lea rdx, [rip + 0x1784cf]   ; 2b5885 "no page"
13d3b6: jmp 0x2b5fcc23a
13d3bb: movsxd rax, dword ptr [r15 + 0x2000]
13d3c2: lea rdi, [rip - 0x137399]   ; 6030
13d3c9: mov qword ptr [r15 + rax], rdi
13d3cd: lea rdi, [rip + 0x178564]   ; 2b5938 "FF D0 48 83 C4 28 41 5B 41 5A 41 59 41 58 5A 59 E9"
13d3d4: mov eax, 0x46
13d3d9: add dword ptr [r15 + 0x2000], 8
13d3e1: jmp 0x2b5fcd41c
13d3e3: mov rcx, rdi
13d3e6: lea rdx, [rip + 0x154272]   ; 29165f "%2x"
13d3ed: mov r8, r13
13d3f0: add rdi, 2
13d3f4: call 0x2b60fc6e0   ; fn 26c6e0
13d3f9: movsxd rax, dword ptr [r15 + 0x2000]
13d400: mov edx, dword ptr [rsp + 0x130]
13d407: lea ecx, [rax + 1]
13d40a: mov dword ptr [r15 + 0x2000], ecx
13d411: mov byte ptr [r15 + rax], dl
13d415: movzx eax, byte ptr [rdi]
13d418: test al, al
13d41a: je 0x2b5fcd426
13d41c: cmp al, 0x20
13d41e: jne 0x2b5fcd3e3
13d420: add rdi, 1
13d424: jmp 0x2b5fcd415
13d426: movsxd rdx, dword ptr [r15 + 0x2000]
13d42d: mov rcx, qword ptr [r15 + 0x2008]
13d434: mov qword ptr [rsp + 0x60], r12
13d439: lea rax, [rsi + 0x438c0]
13d440: mov r12, rbx
13d443: lea rbx, [rip + 0x178526]   ; 2b5970 "51 52 41 50 41 51 41 52 41 53 48 83 EC 28 49 8B D6 48 B8"
13d44a: lea rcx, [rcx + rdx + 4]
13d44f: sub rax, rcx
13d452: movsxd rcx, eax
13d455: cmp rcx, rax
13d458: sete cl
13d45b: movzx ecx, cl
13d45e: and dword ptr [r15 + 0x2004], ecx
13d465: mov dword ptr [r15 + rdx], eax
13d469: mov eax, dword ptr [r15 + 0x2000]
13d470: lea edi, [rax + 4]
13d473: mov rax, qword ptr [r15 + 0x2008]
13d47a: mov dword ptr [r15 + 0x2000], edi
13d481: mov qword ptr [rsp + 0x58], rax
13d486: mov eax, 0x35
13d48b: jmp 0x2b5fcd4c6
13d48d: mov rcx, rbx
13d490: lea rdx, [rip + 0x1541c8]   ; 29165f "%2x"
13d497: mov r8, r13
13d49a: add rbx, 2
13d49e: call 0x2b60fc6e0   ; fn 26c6e0
13d4a3: movsxd rax, dword ptr [r15 + 0x2000]
13d4aa: mov edx, dword ptr [rsp + 0x130]
13d4b1: lea ecx, [rax + 1]
13d4b4: mov dword ptr [r15 + 0x2000], ecx
13d4bb: mov byte ptr [r15 + rax], dl
13d4bf: movzx eax, byte ptr [rbx]
13d4c2: test al, al
13d4c4: je 0x2b5fcd4d0
13d4c6: cmp al, 0x20
13d4c8: jne 0x2b5fcd48d
13d4ca: add rbx, 1
13d4ce: jmp 0x2b5fcd4bf
13d4d0: movsxd rax, dword ptr [r15 + 0x2000]
13d4d7: lea rcx, [rip - 0x12e5ee]   ; eef0
13d4de: lea rbx, [rip + 0x1782e3]   ; 2b57c8 "FF D0 48 83 C4 28 41 5B 41 5A 41 59 41 58 5A 59 C3"
13d4e5: mov qword ptr [r15 + rax], rcx
13d4e9: mov eax, 0x46
13d4ee: add dword ptr [r15 + 0x2000], 8
13d4f6: jmp 0x2b5fcd531
13d4f8: mov rcx, rbx
13d4fb: lea rdx, [rip + 0x15415d]   ; 29165f "%2x"
13d502: mov r8, r13
13d505: add rbx, 2
13d509: call 0x2b60fc6e0   ; fn 26c6e0
13d50e: movsxd rax, dword ptr [r15 + 0x2000]
13d515: mov edx, dword ptr [rsp + 0x130]
13d51c: lea ecx, [rax + 1]
13d51f: mov dword ptr [r15 + 0x2000], ecx
13d526: mov byte ptr [r15 + rax], dl
13d52a: movzx eax, byte ptr [rbx]
13d52d: test al, al
13d52f: je 0x2b5fcd53b
13d531: cmp al, 0x20
13d533: jne 0x2b5fcd4f8
13d535: add rbx, 1
13d539: jmp 0x2b5fcd52a
13d53b: mov rbx, r12
13d53e: mov r12, qword ptr [rsp + 0x60]
13d543: mov dword ptr [rsp + 0x60], edi
13d547: mov eax, dword ptr [r15 + 0x2000]
13d54e: mov qword ptr [rsp + 0x68], rbx
13d553: xor ebx, ebx
13d555: cdqe 
13d557: add rax, qword ptr [r15 + 0x2008]
13d55e: lea rdi, [rip + 0x1566a3]   ; 293c08 "48 B8"
13d565: mov qword ptr [r13 + rbx], rax
13d56a: mov eax, 0x34
13d56f: jmp 0x2b5fcd5af
13d571: mov rcx, rdi
13d574: lea rdx, [rip + 0x1540e4]   ; 29165f "%2x"
13d57b: add rdi, 2
13d57f: lea r8, [rsp + 0x108]
13d587: call 0x2b60fc6e0   ; fn 26c6e0
13d58c: movsxd rax, dword ptr [r15 + 0x2000]
13d593: mov edx, dword ptr [rsp + 0x108]
13d59a: lea ecx, [rax + 1]
13d59d: mov dword ptr [r15 + 0x2000], ecx
13d5a4: mov byte ptr [r15 + rax], dl
13d5a8: movzx eax, byte ptr [rdi]
13d5ab: test al, al
13d5ad: je 0x2b5fcd5b9
13d5af: cmp al, 0x20
13d5b1: jne 0x2b5fcd571
13d5b3: add rdi, 1
13d5b7: jmp 0x2b5fcd5a8
13d5b9: movsxd rax, dword ptr [r15 + 0x2000]
13d5c0: lea rdi, [rip + 0x5f8f21]   ; 7364e8
13d5c7: mov qword ptr [r15 + rax], rdi
13d5cb: lea rdi, [rip + 0x1783d7]   ; 2b59a9 "48 C7 00 00 00 00 00 E9"
13d5d2: mov eax, 0x34
13d5d7: add dword ptr [r15 + 0x2000], 8
13d5df: jmp 0x2b5fcd61f
13d5e1: mov rcx, rdi
13d5e4: lea rdx, [rip + 0x154074]   ; 29165f "%2x"
13d5eb: add rdi, 2
13d5ef: lea r8, [rsp + 0x108]
13d5f7: call 0x2b60fc6e0   ; fn 26c6e0
13d5fc: movsxd rax, dword ptr [r15 + 0x2000]
13d603: mov edx, dword ptr [rsp + 0x108]
13d60a: lea ecx, [rax + 1]
13d60d: mov dword ptr [r15 + 0x2000], ecx
13d614: mov byte ptr [r15 + rax], dl
13d618: movzx eax, byte ptr [rdi]
13d61b: test al, al
13d61d: je 0x2b5fcd629
13d61f: cmp al, 0x20
13d621: jne 0x2b5fcd5e1
13d623: add rdi, 1
13d627: jmp 0x2b5fcd618
13d629: lea rax, [rip + 0x18b394]   ; 2c89c4
13d630: movsxd rcx, dword ptr [r15 + 0x2000]
13d637: mov r8, qword ptr [r15 + 0x2008]
13d63e: mov eax, dword ptr [rax + rbx]
13d641: lea r8, [r8 + rcx + 4]
13d646: add rax, rsi
13d649: sub rax, r8
13d64c: movsxd r8, eax
13d64f: cmp r8, rax
13d652: sete r8b
13d656: add rbx, 8
13d65a: movzx r8d, r8b
13d65e: and dword ptr [r15 + 0x2004], r8d
13d665: mov dword ptr [r15 + rcx], eax
13d669: mov eax, dword ptr [r15 + 0x2000]
13d670: add eax, 4
13d673: mov dword ptr [r15 + 0x2000], eax
13d67a: cmp rbx, 0x28
13d67e: jne 0x2b5fcd555
13d684: mov edx, dword ptr [r15 + 0x2004]
13d68b: mov rbx, qword ptr [rsp + 0x68]
13d690: test edx, edx
13d692: jne 0x2b5fcd6f0
13d694: mov rcx, r15
13d697: call 0x2b60fca88   ; fn 26ca88
13d69c: jmp 0x2b5fcc330
13d6a1: lea rbp, [rip + 0x177f18]   ; 2b55c0 "C7 44 24 28 08 00 00 00 C7 44 24 20 08 00 00 00 B8 08 00 00 00 41 83 BC 24 80 43 00 00 01 "
13d6a8: jmp 0x2b5fcd6e6
13d6aa: mov rcx, rbp
13d6ad: lea rdx, [rip + 0x153fab]   ; 29165f "%2x"
13d6b4: mov r8, r13
13d6b7: add rbp, 2
13d6bb: call 0x2b60fc6e0   ; fn 26c6e0
13d6c0: movsxd rax, dword ptr [rdi + 0x2000]
13d6c7: mov edx, dword ptr [rsp + 0x130]
13d6ce: lea ecx, [rax + 1]
13d6d1: mov dword ptr [rdi + 0x2000], ecx
13d6d7: mov byte ptr [rdi + rax], dl
13d6da: movzx eax, byte ptr [rbp]
13d6de: test al, al
13d6e0: je 0x2b5fcd7f2
13d6e6: cmp al, 0x20
13d6e8: jne 0x2b5fcd6aa
13d6ea: add rbp, 1
13d6ee: jmp 0x2b5fcd6da
13d6f0: movsxd rdx, dword ptr [rsp + 0x48]
13d6f5: movsxd rdi, dword ptr [rsp + 0x60]
13d6fa: movsxd r8, eax
13d6fd: lea rcx, [r12 + rdx]
13d701: mov rdx, qword ptr [rsp + 0x58]
13d706: mov qword ptr [rsp + 0x58], r8
13d70b: mov qword ptr [rsp + 0x48], rcx
13d710: mov rcx, r12
13d713: add rdi, rdx
13d716: mov rdx, r15
13d719: call 0x2b60fca40   ; fn 26ca40
13d71e: call qword ptr [rsp + 0x50]
13d722: mov rdx, r12
13d725: mov r8, qword ptr [rsp + 0x58]
13d72a: mov r12, r13
13d72d: mov rcx, rax
13d730: call qword ptr [rsp + 0x40]
13d734: mov rax, qword ptr [rsp + 0x48]
13d739: mov r8d, 5
13d73f: lea rdx, [rsi + 0x19ad85]
13d746: lea rcx, [rsi + 0x19ad80]
13d74d: mov dword ptr [rsp + 0x108], 0xe8
13d758: sub rax, rdx
13d75b: lea rdx, [rsp + 0x108]
13d763: mov dword ptr [rsp + 0x109], eax
13d76a: call 0x2b5ea4f70   ; fn 14f70
13d76f: lea rax, [rsi + 0x456b7]
13d776: lea rcx, [rsi + 0x456b2]
13d77d: mov r8d, 5
13d783: sub rdi, rax
13d786: lea rdx, [rsp + 0x108]
13d78e: mov dword ptr [rsp + 0x109], edi
13d795: lea rdi, [rsp + 0x158]
13d79d: call 0x2b5ea4f70   ; fn 14f70
13d7a2: mov eax, dword ptr [rbp]
13d7a5: mov rdx, qword ptr [r12]
13d7a9: add r12, 8
13d7ad: add rbp, 8
13d7b1: mov r8d, 5
13d7b7: lea rcx, [rsi + rax + 5]
13d7bc: sub rdx, rcx
13d7bf: lea rcx, [rsi + rax]
13d7c3: mov dword ptr [rsp + 0x109], edx
13d7ca: lea rdx, [rsp + 0x108]
13d7d2: call 0x2b5ea4f70   ; fn 14f70
13d7d7: cmp rdi, r12
13d7da: jne 0x2b5fcd7a2
13d7dc: mov edx, 5
13d7e1: lea rcx, [rip + 0x1788a0]   ; 2b6088 "[EgAlt] crest CARD DATA art hook: installed (open, face draw, %d menu resets)"
13d7e8: call 0x2b5e91540   ; fn 1540
13d7ed: jmp 0x2b5fcd694
13d7f2: lea rbp, [rip + 0x177e27]   ; 2b5620 "C7 44 24 28 0A 00 00 00 C7 44 24 20 0A 00 00 00 B8 0A 00 00 00 E9"
13d7f9: mov eax, 0x43
13d7fe: jmp 0x2b5fcd838
13d800: mov rcx, rbp
13d803: lea rdx, [rip + 0x153e55]   ; 29165f "%2x"
13d80a: mov r8, r13
13d80d: add rbp, 2
13d811: call 0x2b60fc6e0   ; fn 26c6e0
13d816: movsxd rax, dword ptr [rdi + 0x2000]
13d81d: mov edx, dword ptr [rsp + 0x130]
13d824: lea ecx, [rax + 1]
13d827: mov dword ptr [rdi + 0x2000], ecx
13d82d: mov byte ptr [rdi + rax], dl
13d830: movzx eax, byte ptr [rbp]
13d834: test al, al
13d836: je 0x2b5fcd842
13d838: cmp al, 0x20
13d83a: jne 0x2b5fcd800
13d83c: add rbp, 1
13d840: jmp 0x2b5fcd830
13d842: movsxd rdx, dword ptr [rdi + 0x2000]
13d849: lea rax, [rsi + 0x1c94e5]
13d850: jmp 0x2b5fccc55
13d855: lea rdx, [rip + 0x177aeb]   ; 2b5347 "tab -> category site differs"
13d85c: jmp 0x2b5fcab50
13d861: mov rcx, qword ptr [rsp + 0x48]
13d866: movsxd rdx, dword ptr [rsp + 0x58]
13d86b: movsxd r12, r12d
13d86e: movsxd r8, eax
13d871: movsxd r15, dword ptr [rsp + 0xb0]
13d879: mov r10, qword ptr [rsp + 0x60]
13d87e: add rdx, rcx
13d881: movsxd rbp, dword ptr [rsp + 0xa8]
13d889: mov qword ptr [rsp + 0x58], rdx
13d88e: mov rdx, qword ptr [rsp + 0x68]
13d893: add r12, r10
13d896: mov r10, qword ptr [rsp + 0x70]
13d89b: mov qword ptr [rsp + 0x68], r8
13d8a0: add rdx, r15
13d8a3: mov r15, qword ptr [rsp + 0x80]
13d8ab: mov qword ptr [rsp + 0x60], rdx
13d8b0: movsxd rdx, dword ptr [rsp + 0x90]
13d8b8: add rbp, r10
13d8bb: add r15, rdx
13d8be: mov rdx, rdi
13d8c1: call 0x2b60fca40   ; fn 26ca40
13d8c6: call qword ptr [rsp + 0x50]
13d8ca: mov r8, qword ptr [rsp + 0x68]
13d8cf: mov rdx, qword ptr [rsp + 0x48]
13d8d4: mov rcx, rax
13d8d7: call qword ptr [rsp + 0x40]
13d8db: cmp r14d, 0xa
13d8df: mov eax, 0x1d
13d8e4: mov r8d, 8
13d8ea: cmove r8, rax
13d8ee: mov rax, qword ptr [rsp + 0x58]
13d8f3: lea rdx, [rsi + 0x1c94cd]
13d8fa: lea rcx, [rsi + 0x1c94c8]
13d901: movups xmmword ptr [rsp + 0x135], xmm6
13d909: sub rax, rdx
13d90c: mov rdx, r13
13d90f: mov byte ptr [rsp + 0x130], 0xe9
13d917: mov dword ptr [rsp + 0x131], eax
13d91e: movups xmmword ptr [rsp + 0x140], xmm6
13d926: call 0x2b5ea4f70   ; fn 14f70
13d92b: movdqa xmm0, xmmword ptr [rip + 0x1da3fd]   ; 317d30
13d933: mov rdx, r13
13d936: lea rax, [rsi + 0x1cd886]
13d93d: sub r12, rax
13d940: lea rcx, [rsi + 0x1cd881]
13d947: mov r8d, 8
13d94d: mov byte ptr [rsp + 0x130], 0xe9
13d955: movups xmmword ptr [rsp + 0x135], xmm0
13d95d: mov dword ptr [rsp + 0x131], r12d
13d965: movups xmmword ptr [rsp + 0x140], xmm0
13d96d: call 0x2b5ea4f70   ; fn 14f70
13d972: movdqa xmm0, xmmword ptr [rip + 0x1da3b6]   ; 317d30
13d97a: mov rdx, r13
13d97d: lea rax, [rsi + 0x1cd217]
13d984: sub r15, rax
13d987: lea rcx, [rsi + 0x1cd212]
13d98e: mov r8d, 8
13d994: mov byte ptr [rsp + 0x130], 0xe9
13d99c: movups xmmword ptr [rsp + 0x135], xmm0
13d9a4: mov dword ptr [rsp + 0x131], r15d
13d9ac: movups xmmword ptr [rsp + 0x140], xmm0
13d9b4: call 0x2b5ea4f70   ; fn 14f70
13d9b9: mov rax, qword ptr [rsp + 0x60]
13d9be: movdqa xmm0, xmmword ptr [rip + 0x1da36a]   ; 317d30
13d9c6: lea rdx, [rsi + 0x1c952b]
13d9cd: lea rcx, [rsi + 0x1c9526]
13d9d4: mov r8d, 9
13d9da: mov byte ptr [rsp + 0x130], 0xe9
13d9e2: sub rax, rdx
13d9e5: mov rdx, r13
13d9e8: movups xmmword ptr [rsp + 0x135], xmm0
13d9f0: mov dword ptr [rsp + 0x131], eax
13d9f7: movups xmmword ptr [rsp + 0x140], xmm0
13d9ff: call 0x2b5ea4f70   ; fn 14f70
13da04: mov r12, qword ptr [rsp + 0x88]
13da0c: mov eax, dword ptr [r12]
13da10: mov rdx, rbp
13da13: mov r8d, 0xffff9000
13da19: mov dword ptr [rsp + 0x130], 0xe8
13da24: mov word ptr [rsp + 0x134], r8w
13da2d: mov r8d, 6
13da33: add r12, 4
13da37: lea rcx, [rsi + rax + 5]
13da3c: sub rdx, rcx
13da3f: lea rcx, [rsi + rax]
13da43: mov dword ptr [rsp + 0x131], edx
13da4a: mov rdx, r13
13da4d: call 0x2b5ea4f70   ; fn 14f70
13da52: lea rax, [rip + 0x18b033]   ; 2c8a8c "select"
13da59: cmp r12, rax
13da5c: jne 0x2b5fcda0c
13da5e: mov edx, r14d
13da61: lea rcx, [rip + 0x178478]   ; 2b5ee0 "[EgAlt] tab layout: %d aligned drawing/mouse rows; setup row: 9 slots"
13da68: call 0x2b5e91540   ; fn 1540
13da6d: jmp 0x2b5fcd389
13da72: mov eax, dword ptr [rdi]
13da74: lea rcx, [rip + 0x177e3f]   ; 2b58ba "48 8D 51 E8"
13da7b: test eax, eax
13da7d: je 0x2b5fcda94
13da7f: cmp eax, 1
13da82: lea rcx, [rip + 0x177e52]   ; 2b58db "48 8B 91 C4 5B 00 00"
13da89: lea rax, [rip + 0x177e36]   ; 2b58c6 "48 8B 97 A8 85 00 00"
13da90: cmove rcx, rax
13da94: mov eax, 0x34
13da99: mov rbx, rcx
13da9c: jmp 0x2b5fcdadc
13da9e: mov rcx, rbx
13daa1: lea rdx, [rip + 0x153bb7]   ; 29165f "%2x"
13daa8: add rbx, 2
13daac: lea r8, [rsp + 0x108]
13dab4: call 0x2b60fc6e0   ; fn 26c6e0
13dab9: movsxd rax, dword ptr [r15 + 0x2000]
13dac0: mov edx, dword ptr [rsp + 0x108]
13dac7: lea ecx, [rax + 1]
13daca: mov dword ptr [r15 + 0x2000], ecx
13dad1: mov byte ptr [r15 + rax], dl
13dad5: movzx eax, byte ptr [rbx]
13dad8: test al, al
13dada: je 0x2b5fcdae6
13dadc: cmp al, 0x20
13dade: jne 0x2b5fcda9e
13dae0: add rbx, 1
13dae4: jmp 0x2b5fcdad5
13dae6: mov eax, 0x34
13daeb: lea rbx, [rip + 0x177dfe]   ; 2b58f0 "41 B8"
13daf2: jmp 0x2b5fcdb32
13daf4: mov rcx, rbx
13daf7: lea rdx, [rip + 0x153b61]   ; 29165f "%2x"
13dafe: add rbx, 2
13db02: lea r8, [rsp + 0x108]
13db0a: call 0x2b60fc6e0   ; fn 26c6e0
13db0f: movsxd rax, dword ptr [r15 + 0x2000]
13db16: mov edx, dword ptr [rsp + 0x108]
13db1d: lea ecx, [rax + 1]
13db20: mov dword ptr [r15 + 0x2000], ecx
13db27: mov byte ptr [r15 + rax], dl
13db2b: movzx eax, byte ptr [rbx]
13db2e: test al, al
13db30: je 0x2b5fcdb3c
13db32: cmp al, 0x20
13db34: jne 0x2b5fcdaf4
13db36: add rbx, 1
13db3a: jmp 0x2b5fcdb2b
13db3c: mov eax, dword ptr [rdi + 4]
13db3f: movsxd rdx, dword ptr [r15 + 0x2000]
13db46: lea rbx, [rip + 0x1560bb]   ; 293c08 "48 B8"
13db4d: shl eax, 8
13db50: or eax, ebp
13db52: mov dword ptr [r15 + rdx], eax
13db56: mov eax, 0x34
13db5b: add dword ptr [r15 + 0x2000], 4
13db63: jmp 0x2b5fcdba3
13db65: mov rcx, rbx
13db68: lea rdx, [rip + 0x153af0]   ; 29165f "%2x"
13db6f: add rbx, 2
13db73: lea r8, [rsp + 0x108]
13db7b: call 0x2b60fc6e0   ; fn 26c6e0
13db80: movsxd rax, dword ptr [r15 + 0x2000]
13db87: mov edx, dword ptr [rsp + 0x108]
13db8e: lea ecx, [rax + 1]
13db91: mov dword ptr [r15 + 0x2000], ecx
13db98: mov byte ptr [r15 + rax], dl
13db9c: movzx eax, byte ptr [rbx]
13db9f: test al, al
13dba1: je 0x2b5fcdbad
13dba3: cmp al, 0x20
13dba5: jne 0x2b5fcdb65
13dba7: add rbx, 1
13dbab: jmp 0x2b5fcdb9c
13dbad: movsxd rax, dword ptr [r15 + 0x2000]
13dbb4: lea rbx, [rip - 0x12ed9b]   ; ee20
13dbbb: mov qword ptr [r15 + rax], rbx
13dbbf: mov eax, 0x46
13dbc4: lea rbx, [rip + 0x177bfd]   ; 2b57c8 "FF D0 48 83 C4 28 41 5B 41 5A 41 59 41 58 5A 59 C3"
13dbcb: add dword ptr [r15 + 0x2000], 8
13dbd3: jmp 0x2b5fcdc13
13dbd5: mov rcx, rbx
13dbd8: lea rdx, [rip + 0x153a80]   ; 29165f "%2x"
13dbdf: add rbx, 2
13dbe3: lea r8, [rsp + 0x108]
13dbeb: call 0x2b60fc6e0   ; fn 26c6e0
13dbf0: movsxd rax, dword ptr [r15 + 0x2000]
13dbf7: mov edx, dword ptr [rsp + 0x108]
13dbfe: lea ecx, [rax + 1]
13dc01: mov dword ptr [r15 + 0x2000], ecx
13dc08: mov byte ptr [r15 + rax], dl
13dc0c: movzx eax, byte ptr [rbx]
13dc0f: test al, al
13dc11: je 0x2b5fcdc1d
13dc13: cmp al, 0x20
13dc15: jne 0x2b5fcdbd5
13dc17: add rbx, 1
13dc1b: jmp 0x2b5fcdc0c
13dc1d: add rbp, 1
13dc21: cmp rbp, 6
13dc25: je 0x2b5fcdc43
13dc27: mov rax, qword ptr [r15 + 0x2008]
13dc2e: add rdi, 0x10
13dc32: jmp 0x2b5fcc956
13dc37: lea rdx, [rip + 0x177c47]   ; 2b5885 "no page"
13dc3e: jmp 0x2b5fcc2d5
13dc43: mov ecx, dword ptr [r15 + 0x2004]
13dc4a: mov rbx, qword ptr [rsp + 0x58]
13dc4f: test ecx, ecx
13dc51: jne 0x2b5fcdc60
13dc53: mov rcx, r15
13dc56: call 0x2b60fca88   ; fn 26ca88
13dc5b: jmp 0x2b5fcc2e1
13dc60: movsxd rdi, dword ptr [r15 + 0x2000]
13dc67: mov rbp, qword ptr [rsp + 0x48]
13dc6c: mov rdx, r15
13dc6f: mov r8, rdi
13dc72: mov rcx, rbp
13dc75: call 0x2b60fca40   ; fn 26ca40
13dc7a: call qword ptr [rsp + 0x50]
13dc7e: mov r8, rdi
13dc81: mov rdx, rbp
13dc84: mov rdi, r13
13dc87: mov rcx, rax
13dc8a: call qword ptr [rsp + 0x40]
13dc8e: mov eax, dword ptr [r12]
13dc92: mov rdx, qword ptr [rdi]
13dc95: add rdi, 8
13dc99: add r12, 0x10
13dc9d: mov dword ptr [rsp + 0x108], 0xe8
13dca8: mov r8d, 5
13dcae: lea rcx, [rsi + rax + 5]
13dcb3: sub rdx, rcx
13dcb6: lea rcx, [rsi + rax]
13dcba: mov dword ptr [rsp + 0x109], edx
13dcc1: lea rdx, [rsp + 0x108]
13dcc9: call 0x2b5ea4f70   ; fn 14f70
13dcce: lea rax, [rsp + 0x160]
13dcd6: cmp rdi, rax
13dcd9: jne 0x2b5fcdc8e
13dcdb: mov edx, 6
13dce0: lea rcx, [rip + 0x1782e1]   ; 2b5fc8 "[EgAlt] crest ui-view art hooks: %d sites (detail panel, card view, list, full view)"
13dce7: call 0x2b5e91540   ; fn 1540
13dcec: jmp 0x2b5fcdc53
