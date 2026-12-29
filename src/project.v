/*
 * Copyright (c) 2026 Tanish Waykole
 * SPDX-License-Identifier: Apache-2.0
 */
// Synchronous prototype. One instruction per output interval.
`timescale 1ns/1ps
`default_nettype none
module tt_um_darthraptor178_protocol_emulator(
 input wire [7:0] ui_in, output wire [7:0] uo_out,
 input wire [7:0] uio_in, output wire [7:0] uio_out, uio_oe,
 input wire ena, clk, rst_n
);
 reg [15:0] code [0:15];
 reg [4:0] length, pc;
 reg [7:0] low_byte, payload;
 reg [13:0] remaining;
 reg running, pin, armed, have_low;
 wire [2:0] cmd = uio_in[2:0];
 wire [15:0] insn = code[pc[3:0]];
 assign uio_out = 0;
 assign uio_oe = 0;
 assign uo_out = {3'b0, pin, 3'b0, running};
 wire _unused = &{1'b0,uio_in[7:3]};

 wire store = ena && !running && armed && cmd == 3 && have_low && length < 16;
 always @(posedge clk)
    if (store)
        code[length[3:0]] <= {ui_in, low_byte};

 // rst_n uses the flip-flops' own reset pins, so state is known without a clock.
 // The program memory is not reset; length = 0 marks it as empty.
 always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        running <= 0;
        pin <= 1;
        length <= 0;
        pc <= 0;
        remaining <= 0;
        low_byte <= 0;
        payload <= 0;
        armed <= 0;
        have_low <= 0;
    end else if (!ena) begin
        running <= 0;
        pin <= 1;
        length <= 0;
        pc <= 0;
        remaining <= 0;
        low_byte <= 0;
        payload <= 0;
        armed <= 0;
        have_low <= 0;
    end else begin
        armed <= (cmd == 0);
        if (running) begin
            if (remaining != 0)
                remaining <= remaining - 1'b1;
            else if (pc >= length || insn[15:14] == 2'b11) begin
                running <= 0;
                pin <= 1;
            end else begin
                // Issue consumes the first clock of the interval.
                remaining <= insn[13:0];
                pc <= pc + 1'b1;
                if (insn[15:14] == 2'b10) begin
                    pin <= payload[0];
                    payload <= {1'b0,payload[7:1]};
                end else
                    pin <= insn[14];
            end
        end else if (armed) begin
            case (cmd)
                1: begin length <= 0; have_low <= 0; end
                2: begin low_byte <= ui_in; have_low <= 1; end
                3: if (store) begin
                    length <= length + 1'b1;
                    have_low <= 0;
                end
                4: if (length != 0 && !have_low) begin
                    payload <= ui_in;
                    running <= 1;
                    remaining <= 0;
                    pc <= 0;
                end
                default: begin end
            endcase
        end
    end
 end
endmodule
`default_nettype wire
