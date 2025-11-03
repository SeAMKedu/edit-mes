"""
Write the G-code that is used for the machining of the support in the Kitamura 
machining center.

"""
from datetime import datetime


class NCProgram():
    """Class for creating a NC program for machining of the support."""

    def __init__(
            self, 
            program_num: str, 
            mcx_file: str, 
            tool_def: str,
            dist_to_edge: int,
            tool_radius: int,
            outfile: str
        ) -> None:
        self.program_num = program_num
        self.mcx_file = mcx_file
        self.tool_def = tool_def
        self.dist_to_edge = dist_to_edge
        self.tool_radius = tool_radius
        self.outfile = outfile

        self.blocks = list()
        self.line_number = 0
        self._init_nc_program()


    def _add_block(self, **args):
        """Add a code block to the G-code."""
        self.line_number += 5
        block = f"N{self.line_number}"
        if "gcodes" in args:
            for code in args.get("gcodes", []):
                code = str(code).zfill(2) if code < 10 else code
                block += f" G{code}"
        block += f" H{args.get('h')}" if 'h' in args else ""
        block += self._fmt_value("X", args.get('x', 0)) if 'x' in args else ""
        block += self._fmt_value("Y", args.get('y', 0)) if 'y' in args else ""
        block += self._fmt_value("Z", args.get('z', 0)) if 'z' in args else ""
        block += self._fmt_value("I", args.get('i', 0)) if 'i' in args else ""
        block += self._fmt_value("J", args.get('j', 0)) if 'j' in args else ""
        block += self._fmt_value("F", args.get('f', 0)) if 'f' in args else ""
        block += f" S{args.get('s')}" if 's' in args else ""
        block += f" T{args.get('t')}" if 't' in args else ""
        block += f" M{str(args.get('m')).zfill(2)}" if 'm' in args else ""
        block += f" ({args.get('comment')})" if 'comment' in args else ""
        block += "\n"
        self.blocks.append(block)


    def _calc_point(
            self, circle_r: float, circle_x: float, circle_y: float, edge_x: float, edge_y: float
        ) -> tuple:
        """Calculate the point on the toolpath."""
        x = round(edge_x + self.tool_radius * ((circle_x - edge_x) / circle_r), 3)
        y = round(edge_y + self.tool_radius * ((circle_y - edge_y) / circle_r), 3)
        return (x,y)


    def _fmt_value(self, letter: str, value: float) -> str:
        """Format the value."""
        _value = ""
        if isinstance(value, int):
            # Add a dot at the end of the value.
            _value = f" {letter}{value}."
        elif isinstance(value, float):
            # Set the maximal decimal digits to 3, and remove a single
            # zero before/after the decimal point.
            value = round(value, 3)
            if value > 0.0:
                val = str(value).rstrip("0").lstrip("0")
                _value = f" {letter}{val}"
            elif value == 0.0:
                _value = f" {letter}0."
            elif value < 0.0:
                val = str(abs(value)).rstrip("0").lstrip("0")
                _value = f" {letter}-{val}"
        return _value


    def _init_nc_program(self):
        """Set the first blocks of the NC program."""
        # Date and time.
        m = {
            1: "JAN", 2: "FEB", 3: "MAR", 4: "APR", 5: "MAY", 6: "JUN",
            7: "JUL", 8: "AUG", 9: "SEP", 10: "OCT", 11: "NOV", 12: "DEC"
        }
        d = datetime.now()
        t = f"{d.hour}:{d.minute}"
        t += " AM" if d.hour < 12 else " PM"

        # Add comments to the beginning of the code.
        self.blocks.append("%\n")
        self.blocks.append(f"O0000 ({self.program_num})\n")
        self.blocks.append(f"(MCX FILE  - {self.mcx_file})\n")
        self.blocks.append(f"(PROGRAM   - {self.program_num}.NC)\n")
        self.blocks.append(f"(DATE      - {m[d.month]}-{d.day}-{d.year})\n")
        self.blocks.append(f"(TIME      - {t})\n")
        self.blocks.append(f"({self.tool_def})\n")


    def _make_hole(self, py: float):
        """Add blocks for making the holes into the support part."""
        self._add_block(gcodes=[3], y=py+1.5, i=0, j=0.75, f=560)
        self._add_block(y=py-1.5, z=-0.25, i=0, j=-1.5)
        self._add_block(y=py+1.5, z=-0.5, i=0, j=1.5)
        self._add_block(y=py-1.5, z=-0.75, i=0, j=-1.5)
        self._add_block(y=py+1.5, z=-1, i=0, j=1.5)
        self._add_block(y=py-1.5, z=-1.25, i=0, j=-1.5)
        self._add_block(y=py+1.5, z=-1.5, i=0, j=1.5)
        self._add_block(y=py-1.5, z=-1.75, i=0, j=-1.5)
        self._add_block(y=py+1.5, z=-2, i=0, j=1.5)
        self._add_block(y=py-1.5, i=0, j=-1.5, f=168)
        self._add_block(y=py+1.5, i=0, j=1.5)
        self._add_block(y=py, i=0, j=-0.75)
        self._add_block(gcodes=[0], z=10)
        self._add_block(z=50)


    def _write_ncfile(self):
        """Write the blocks (i.e. lines) into the NC file."""
        self.blocks.append("%\n") # last line
        with open(self.outfile, "w") as ncfile:
            ncfile.writelines(self.blocks)


    def write(self, d1: int, d2: int, d3: int,  coordinates: dict):
        """Write the NC program to machine the support."""
        # In the coordinate system of the Finite Element Analysis, 
        # the origo of the support is at the center point of the top 
        # left hole. In the coordinate system of the NC program, 
        # however, this point is at (+57,-15). Thus, 57 mm are added
        # to X values and 15 mm are substracted from Y values.
        offset_x = 57 # safety zone (30) + tool diameter (12)
        offset_y = -15
        # Coordinates of the holes P1, P2, and P3.
        p1x = 57
        p1y = -15
        p2x = p1x
        p2y = p1y - d1
        p3x = p1x + d2
        p3y = p1y - d3
        # Coordinates of the points Q1 and Q2.
        q1x = coordinates["q1x"] + offset_x
        q1y = coordinates["q1y"] + offset_y
        q2x = coordinates["q2x"] + offset_x
        q2y = coordinates["q2y"] + offset_y
        # Coordinates of the points on the edge of the support.
        q1p1x = coordinates["q1p1x"] + offset_x
        q1p1y = coordinates["q1p1y"] + offset_y
        q1p3x = coordinates["q1p3x"] + offset_x
        q1p3y = coordinates["q1p3y"] + offset_y
        q2p2x = coordinates["q2p2x"] + offset_x
        q2p2y = coordinates["q2p2y"] + offset_y
        q2p3x = coordinates["q2p3x"] + offset_x
        q2p3y = coordinates["q2p3y"] + offset_y
        # Radii R1 and R2.
        r1 = coordinates["r1"]
        r2 = coordinates["r2"]

        # Points of the tool path.
        tp1x, tp1y = (p1x, p1y + self.dist_to_edge + self.tool_radius + 30)
        tp2x, tp2y = (tp1x, tp1y - 30)
        tp3x, tp3y = self._calc_point(r1, q1x, q1y, q1p1x, q1p1y)
        tp4x, tp4y = self._calc_point(r1, q1x, q1y, q1p3x, q1p3y)
        tp5x, tp5y = (p3x + self.dist_to_edge + self.tool_radius, p3y)
        tp6x, tp6y = self._calc_point(r2, q2x, q2y, q2p3x, q2p3y)
        tp7x, tp7y = self._calc_point(r2, q2x, q2y, q2p2x, q2p2y)
        tp8x, tp8y = (p2x - self.dist_to_edge - self.tool_radius, p2y)
        tp9x, tp9y = (p1x - self.dist_to_edge - self.tool_radius, p1y)

        self._add_block(gcodes=[0, 17, 21, 40, 80, 90])
        self._add_block(gcodes=[91, 28], z=0)
        self._add_block(comment="COMPENSATION TYPE - COMPUTER")
        self._add_block(t=40, m=6, comment="12 R390-11-ALU")
        self._add_block(comment="MAX - Z50.")
        self._add_block(comment="MIN - Z-5.")

        # Blocks for machining the 1st mounting hole.
        self._add_block(gcodes=[0, 17, 90, 58], x=p1x, y=p1y, s=8000, m=3)
        self._add_block(gcodes=[43], h=40, z=50)
        self._add_block(z=5)
        self._add_block(gcodes=[94, 1], z=0, f=600)
        self._make_hole(p1y)

        # Blocks for machining the 2nd mounting hole.
        self._add_block(x=p2x, y=p2y)
        self._add_block(z=5)
        self._add_block(gcodes=[1], z=0, f=600)
        self._make_hole(p2y)

        # Blocks for machining the 3rd mounting hole.
        self._add_block(x=p3x, y=p3y)
        self._add_block(z=5)
        self._add_block(gcodes=[1], z=0, f=600)
        self._make_hole(p3y)

        # Blocks for machining the outer edge of the support.
        self._add_block(s=8000, m=3)
        self._add_block(x=tp1x, y=tp1y)
        self._add_block(z=10)
        self._add_block(gcodes=[1], z=-5.0, f=400)
        self._add_block(y=tp2y, f=572.9)
        self._add_block(gcodes=[2], x=tp3x, y=tp3y, i=p1x-tp2x, j=p1y-tp2y)
        self._add_block(gcodes=[3], x=tp4x, y=tp4y, i=q1x-tp3x, j=q1y-tp3y)
        self._add_block(gcodes=[2], x=tp5x, y=tp5y, i=p3x-tp4x, j=p3y-tp4y)
        self._add_block(gcodes=[2], x=tp6x, y=tp6y, i=p3x-tp5x, j=p3y-tp5y)
        self._add_block(gcodes=[3], x=tp7x, y=tp7y, i=q2x-tp6x, j=q2y-tp6y)
        self._add_block(gcodes=[2], x=tp8x, y=tp8y, i=p2x-tp7x, j=p2y-tp7y)
        self._add_block(gcodes=[1], y=p1y)
        self._add_block(gcodes=[2], x=tp2x, y=tp2y, i=p1x-tp9x, j=p1y-tp9y)
        self._add_block(gcodes=[1], x=p1x+10)
        self._add_block(gcodes=[1], x=p1x, y=tp1y)
        self._add_block(gcodes=[0], z=50)
        self._add_block(m=5)
        self._add_block(gcodes=[91, 28], z=0.)
        self._add_block(gcodes=[28], y=0.)
        self._add_block(gcodes=[90])
        self._add_block(m=30)

        self._write_ncfile()
