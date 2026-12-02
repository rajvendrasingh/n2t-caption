// Box.asm
// Roll No : 2501010274
// K       : 74
//
// Box parameters:
//   Start row  : 74
//   Height     : 20 rows
//   Width      : 3 words  (48 pixels)   [16 * ((74 mod 4) + 1) = 16*3 = 48]
//
// Screen layout: each row = 32 words, one word = 16 pixels.
// SCREEN = 16384
// Row 74 starts at: SCREEN + 32*74 = 16384 + 2368 = 18752
//
// Algorithm:
//   LOOP:
//     if KBD == 0 goto ERASE
//     Draw box (fill = -1)
//     goto LOOP
//     ERASE:
//     Clear box (fill = 0)
//     goto LOOP
//
// Drawing / clearing sub-routine:
//   rowPtr = SCREEN + 32*74   (= 18752)
//   row_count = 20
//   ROWLOOP:
//     word_count = 3
//     colPtr = rowPtr
//     COLLOOP:
//       RAM[colPtr] = fill
//       colPtr++
//       word_count--
//       if word_count > 0 goto COLLOOP
//     rowPtr = rowPtr + 32    (advance one full screen row)
//     row_count--
//     if row_count > 0 goto ROWLOOP

(LOOP)
    @KBD
    D=M
    @DRAW
    D;JNE          // key pressed -> draw
    @ERASE
    0;JMP

(DRAW)
    @fill
    M=-1
    @DOSTROKE
    0;JMP

(ERASE)
    @fill
    M=0
    @DOSTROKE
    0;JMP

(DOSTROKE)
    // rowPtr = 18752  (SCREEN + 32*74)
    @18752
    D=A
    @rowPtr
    M=D
    // row_count = 20
    @20
    D=A
    @rowCount
    M=D

(ROWLOOP)
    // word_count = 3
    @3
    D=A
    @wordCount
    M=D
    // colPtr = rowPtr
    @rowPtr
    D=M
    @colPtr
    M=D

(COLLOOP)
    // RAM[colPtr] = fill
    @fill
    D=M
    @colPtr
    A=M
    M=D
    // colPtr++
    @colPtr
    M=M+1
    // wordCount--
    @wordCount
    MD=M-1
    @COLLOOP
    D;JGT       // if wordCount > 0 keep filling columns

    // advance rowPtr by 32
    @32
    D=A
    @rowPtr
    M=D+M
    // rowCount--
    @rowCount
    MD=M-1
    @ROWLOOP
    D;JGT       // if rowCount > 0 keep filling rows

    @LOOP
    0;JMP
