`timescale 1ns/1ps
module digital_controller (
    input  wire clk,
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output reg  y
);
    // Synchronous active-high reset, highest priority.
    always @(posedge clk) begin
        if (reset)
            y <= 1'b0;
        else if (enable)
            y <= input_a & input_b;
        else
            y <= 1'b0;
    end
endmodule
